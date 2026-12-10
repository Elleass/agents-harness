"""Offline domain profile tests. No real PSIM/MCP or client configuration."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import agent_setup as agents
import domain_profiles as profiles
import setup


class DomainTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()/'project'
        self.root.mkdir()
        agents.git(self.root,'init','-q')
        self.shared = self.root.parent/'shared'
        self.shared.mkdir()
        (self.shared/'index.md').write_text('private',encoding='utf-8')
        self.agent = self.root/'.opencode/agents/psim-specialist.md'
        self.index = self.root/'.knowledge/psim-specialist/index.md'
        self.profile = {'shared_knowledge':str(self.shared),'knowledge_write_files':['index.md'], 'mcp':{'server':'demo','read_tools':['demo_status'],'test_write_tools':['demo_fixture_update'],'test_only':True}}

    def install(self, profile=None, update=False, legacy=False):
        agents.install_project(self.root,['opencode'],'psim-specialist',legacy,profile,update)
        return self.agent.read_text(encoding='utf-8')

    def test_default_deny(self):
        text = self.install()
        self.assertIn('action: "*"\n    resource: "*"\n    effect: deny',text)
        self.assertIn('MCP read-only (wyłącznie jawna lista): brak.',text)
        self.assertIn('action: "external_directory"\n    resource: "*"\n    effect: ask',text)
        self.assertNotIn('MCP test-write (wymaga zgody): demo_',text)
        self.assertNotIn('action: "edit"',text)

    def test_profile_rules(self):
        text = self.install(self.profile)
        self.assertIn('action: "demo_status"\n    resource: "*"\n    effect: allow',text)
        self.assertIn('action: "demo_fixture_update"\n    resource: "*"\n    effect: ask',text)
        self.assertIn('action: "edit"\n    resource: '+json.dumps((self.shared/'index.md').as_posix())+'\n    effect: ask',text)
        self.assertIn(self.shared.as_posix()+'/index.md',text)
        self.assertIn('action: "external_directory"\n    resource: '+json.dumps(self.shared.as_posix()+'/*')+'\n    effect: allow',text)
        self.assertEqual((self.shared/'index.md').read_text(encoding='utf-8'),'private')
        self.assertTrue(agents.verify_project(self.root,['opencode'],'psim-specialist',profile=self.profile))
        self.assertFalse(agents.verify_project(self.root,['opencode'],'psim-specialist'))

    def test_v1_profile(self):
        text = self.install(self.profile,legacy=True)
        self.assertIn('permission:\n  "*": deny',text)
        self.assertIn('"demo_status": allow',text)
        self.assertIn('"demo_fixture_update": ask',text)
        self.assertNotIn('permissions:',text)

    def test_invalid_profiles_no_mutations(self):
        cases = [
            {'mcp':{'server':'demo','read_tools':['demo_*']}},
            {'mcp':{'server':'demo','read_tools':['other_status']}},
            {'mcp':{'server':'demo','test_write_tools':['demo_fixture_update']}},
            {'mcp':{'server':'demo','read_tools':['demo_status'],'test_write_tools':['demo_status'],'test_only':True}},
            {'mcp':{'server':'external','read_tools':['external_directory']}},
            {'shared_knowledge':str(self.root)},
            {'shared_knowledge':str(self.shared),'knowledge_write_files':['../project/x.md']},
            {'shared_knowledge':str(self.shared),'knowledge_write_files':['AGENTS.md']},
            {'unknown':True},
        ]
        before = (self.root/'.git/info/exclude').read_bytes()
        for profile in cases:
            with self.subTest(profile=profile), self.assertRaises((ValueError,OSError)):
                self.install(profile)
        self.assertFalse(self.agent.exists())
        self.assertEqual((self.root/'.git/info/exclude').read_bytes(),before)
        with self.assertRaises(ValueError):
            agents.install_project(self.root,['claude'],'psim-specialist',profile=self.profile)

    def test_shared_knowledge_other_hosts_read_only(self):
        profile = {'shared_knowledge':str(self.shared)}
        agents.install_project(self.root,['codex','claude'],'psim-specialist',profile=profile)
        self.assertIn(self.shared.as_posix(),(self.root/'.codex/agents/psim-specialist.toml').read_text(encoding='utf-8'))
        self.assertIn(self.shared.as_posix(),(self.root/'.claude/agents/psim-specialist.md').read_text(encoding='utf-8'))
        self.assertTrue(agents.verify_project(self.root,['codex','claude'],'psim-specialist',profile=profile))

    def test_update_backup_and_preserve_notes(self):
        self.install()
        self.agent.write_text('v2.2 original',encoding='utf-8')
        self.index.write_text('keep me',encoding='utf-8')
        with self.assertRaises(RuntimeError): self.install(self.profile)
        text = self.install(self.profile,update=True)
        self.assertIn('demo_status',text)
        self.assertEqual(self.index.read_text(encoding='utf-8'),'keep me')
        backups = list(self.index.parent.glob('agent-backups/*/*.bak'))
        self.assertEqual(len(backups),1)
        self.assertEqual(backups[0].read_text(encoding='utf-8'),'v2.2 original')
        self.assertTrue(agents.ignored(self.root,backups[0].relative_to(self.root)))
        self.install(self.profile,update=True)
        self.assertEqual(len(list(self.index.parent.glob('agent-backups/*/*.bak'))),1)

    def test_update_rollback(self):
        self.install()
        before = self.agent.read_bytes()
        self.index.unlink()
        original = Path.open
        def fail_index(path,*args,**kwargs):
            if path==self.index and args and args[0]=='x':
                raise OSError('simulated failure')
            return original(path,*args,**kwargs)
        with patch.object(Path,'open',fail_index), self.assertRaises(OSError):
            self.install(self.profile,update=True)
        self.assertEqual(self.agent.read_bytes(),before)
        self.assertFalse(list(self.index.parent.glob('agent-backups/*/*.bak')))

    def test_external_read_profile_keeps_write_restrictions(self):
        path = self.shared.as_posix()
        profile = {'read_paths':[path], 'external_read':'deny'}
        text = self.install(profile)
        self.assertIn('action: "external_directory"\n    resource: "*"\n    effect: deny',text)
        self.assertIn('action: "external_directory"\n    resource: '+json.dumps(path+'/*')+'\n    effect: allow',text)
        self.assertNotIn('action: "edit"',text)
        self.assertIn('MCP read-only (wyłącznie jawna lista): brak.',text)
        self.assertTrue(agents.verify_project(self.root,['opencode'],'psim-specialist',profile=profile))

    def test_global_read_profile_formats(self):
        import read_access
        access = read_access.normalize({'read_paths':[self.shared.as_posix()]})
        for legacy in (False,True):
            text = dict(agents.global_agents('opencode',legacy,access))['harness-reviewer.md']
            self.assertIn(self.shared.as_posix()+'/*',text)
            self.assertIn('"edit": deny' if legacy else 'action: "edit"\n    resource: "*"\n    effect: deny',text)
        for host in ('codex','claude'):
            text = next(iter(agents.global_agents(host,False,access)))[1]
            self.assertIn(self.shared.as_posix(),text)

    def test_cli_and_duplicate_json(self):
        file = self.root.parent/'profile.json'
        file.write_text('{"mcp":{},"mcp":{}}',encoding='utf-8')
        with self.assertRaises(ValueError): profiles.load(file)
        file.write_text(json.dumps(self.profile),encoding='utf-8')
        args = ['install','--opencode','--project',str(self.root),'--specialist','psim-specialist','--domain-profile',str(file),'--update-specialist']
        with patch('sys.argv',['setup.py',*args]): self.assertEqual(setup.main(),0)
        with patch('sys.argv',['setup.py','verify',*args[1:-1]]): self.assertEqual(setup.main(),0)
        for bad in [['install','--opencode','--domain-profile',str(file)], ['verify',*args[1:]]]:
            with self.assertRaises(SystemExit): setup.parse_args(bad)


if __name__=='__main__': unittest.main()
