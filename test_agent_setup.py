"""Offline tests; operate on temporary Git repositories only."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import agent_setup as agents
import setup


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()/'project'
        self.root.mkdir()
        subprocess.run(['git','init','-q',str(self.root)],check=True)
        self.name = 'psim-specialist'
        self.hosts = ['opencode']
        self.agent = self.root/'.opencode/agents/psim-specialist.md'
        self.index = self.root/'.knowledge/psim-specialist/index.md'

    def test_native_formats(self):
        for host in ['codex','claude','opencode']:
            entries = dict(agents.global_agents(host))
            self.assertEqual(len(entries),5)
            if host=='codex':
                for name,text in entries.items():
                    # Generated fields are JSON-compatible TOML basic strings.
                    fields = {k:json.loads(v) for k,v in (line.split(' = ',1) for line in text.splitlines())}
                    self.assertEqual(set(fields),{'name','description','developer_instructions'})
                    self.assertEqual(fields['name']+'.toml',name)
                    self.assertIn('Tylko odczyt',fields['developer_instructions'])
            elif host=='claude':
                self.assertIn('tools: Read, Grep, Glob\n',entries['harness-reviewer.md'])
                self.assertIn('WebSearch, WebFetch',entries['harness-researcher.md'])
            else:
                self.assertIn('mode: subagent',entries['harness-reviewer.md'])
                self.assertIn('permissions:',entries['harness-reviewer.md'])
                self.assertIn('- action: "edit"',entries['harness-reviewer.md'])
                self.assertIn('permission:\n  edit: deny',dict(agents.global_agents(host,True))['harness-reviewer.md'])

    def test_project_only_and_idempotent(self):
        (self.root/'AGENTS.md').write_text('existing')
        (self.root/'opencode.json').write_text('{}')
        agents.install_project(self.root,self.hosts,self.name)
        self.assertTrue(self.agent.is_file())
        self.assertTrue(self.index.is_file())
        self.assertIn('.knowledge/psim-specialist/index.md',self.agent.read_text(encoding='utf-8'))
        self.assertFalse((self.root/'.claude').exists())
        self.assertFalse((self.root/'.codex').exists())
        self.assertEqual((self.root/'AGENTS.md').read_text(),'existing')
        self.assertEqual((self.root/'opencode.json').read_text(),'{}')
        self.index.write_text('private knowledge')
        exclude = self.root/'.git/info/exclude'
        original = exclude.read_bytes()
        agents.install_project(self.root,self.hosts,self.name)
        self.assertEqual(self.index.read_text(),'private knowledge')
        self.assertEqual(exclude.read_bytes(),original)
        self.assertTrue(agents.verify_project(self.root,self.hosts,self.name))
        self.assertNotIn('.knowledge',agents.git(self.root,'status','--porcelain').stdout)
        self.assertNotIn('.opencode',agents.git(self.root,'status','--porcelain').stdout)

    def test_multiple_project_hosts(self):
        hosts=['codex','claude','opencode']
        agents.install_project(self.root,hosts,self.name)
        self.assertTrue(agents.verify_project(self.root,hosts,self.name))
        self.assertTrue((self.root/'.codex/agents/psim-specialist.toml').exists())
        self.assertTrue((self.root/'.claude/agents/psim-specialist.md').exists())

    def test_existing_definition_not_overwritten(self):
        self.agent.parent.mkdir(parents=True)
        self.agent.write_text('existing')
        with self.assertRaises(RuntimeError):
            agents.install_project(self.root,self.hosts,self.name)
        self.assertEqual(self.agent.read_text(),'existing')
        self.assertFalse(self.index.exists())

    def test_tracked_knowledge_rejected(self):
        self.index.parent.mkdir(parents=True)
        self.index.write_text('tracked')
        agents.git(self.root,'add',str(self.index))
        with self.assertRaises(RuntimeError):
            agents.install_project(self.root,self.hosts,self.name)
        self.assertFalse(self.agent.exists())

    def test_negated_ignore_rollback(self):
        (self.root/'.gitignore').write_text('!.opencode/agents/psim-specialist.md\n')
        exclude=self.root/'.git/info/exclude'
        before=exclude.read_bytes()
        with self.assertRaises(RuntimeError):
            agents.install_project(self.root,self.hosts,self.name)
        self.assertEqual(exclude.read_bytes(),before)
        self.assertFalse(self.agent.exists())
        self.assertFalse(self.index.exists())

    def test_invalid_name_or_root(self):
        for name in ['../bad-specialist','harness-test-specialist','PSIM','reviewer']:
            with self.assertRaises(ValueError):
                agents.install_project(self.root,self.hosts,name)
        nested=self.root/'nested'; nested.mkdir()
        with self.assertRaises(RuntimeError):
            agents.install_project(nested,self.hosts,self.name)

    def test_symlink_rejected(self):
        other=Path(self.tmp.name)/'outside'; other.mkdir()
        try:
            (self.root/'.opencode').symlink_to(other,target_is_directory=True)
        except OSError:
            self.skipTest('Symlink unavailable')
        with self.assertRaises(RuntimeError):
            agents.install_project(self.root,self.hosts,self.name)
        self.assertEqual(list(other.iterdir()),[])

    def test_write_failure_rollback(self):
        exclude=self.root/'.git/info/exclude'
        before=exclude.read_bytes()
        open_original=Path.open
        def fail_index(path,*args,**kwargs):
            if path==self.index and args and args[0]=='x':
                raise OSError('simulated failure')
            return open_original(path,*args,**kwargs)
        with patch.object(Path,'open',fail_index):
            with self.assertRaises(OSError):
                agents.install_project(self.root,self.hosts,self.name)
        self.assertFalse(self.agent.exists())
        self.assertEqual(exclude.read_bytes(),before)


    def test_project_cli(self):
        args=['install','--opencode','--project',str(self.root),'--specialist',self.name]
        a,hosts=setup.parse_args(args)
        self.assertEqual(hosts,['opencode'])
        self.assertEqual(a.project,self.root)
        for invalid in [args+['--replace'], ['install','--project',str(self.root),'--specialist',self.name], ['install','--opencode','--project',str(self.root)], ['prepare','--opencode','--project',str(self.root),'--specialist',self.name], ['verify','--codex','--opencode-v1']]:
            with self.assertRaises(SystemExit):
                setup.parse_args(invalid)
        with patch.object(setup,'prepare',side_effect=AssertionError('unexpected prepare')), patch.object(setup,'install',side_effect=AssertionError('unexpected global install')):
            with patch('sys.argv',['setup.py',*args]):
                self.assertEqual(setup.main(),0)
            with patch('sys.argv',['setup.py','verify',*args[1:]]):
                self.assertEqual(setup.main(),0)
        self.assertTrue(self.agent.is_file())


if __name__=='__main__': unittest.main()
