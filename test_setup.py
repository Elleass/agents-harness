"""Offline installer tests. Fake repositories; never touch real home or network."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import setup

class InstallerTests(unittest.TestCase):
    def test_metadata_removal(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'SKILL.md'
            p.write_text('---\nname: demo\ndescription: "test"\nallowed-tools: Bash\nhooks:\n  Stop:\n    - hook: script\nmetadata:\n  version: 1\n---\nBody stays.\n', encoding='utf-8')
            setup.neutralize_frontmatter(p)
            self.assertEqual(p.read_text(encoding='utf-8'),'---\nname: demo\ndescription: "test"\nmetadata:\n  version: 1\n---\nBody stays.\n')

    def test_install_backup_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); cache=base/'cache'; cache.mkdir()
            (cache/'revisions.json').write_text('{}', encoding='utf-8')
            source=base/'source'; source.mkdir()
            (source/'SKILL.md').write_text('---\nname: demo\n---\nTest\n',encoding='utf-8')
            def target(host):
                cfg=base/host; return cfg,cfg/('AGENTS.md' if host=='codex' else 'CLAUDE.md'),cfg/'skills'
            hosts=['codex','claude']
            with patch.object(setup,'CACHE',cache), patch.object(setup,'NAMES',['demo']), patch.object(setup,'read_sources',return_value={'demo':source}), patch.object(setup,'targets',side_effect=target):
                setup.install(hosts,False)
                self.assertTrue(setup.verify(hosts))
                first=target('codex')[1]
                first.write_text('old instruction',encoding='utf-8')
                module = base/'codex'/'collaboration'/'workflow'/'planning.md'
                module.write_text('old module', encoding='utf-8')
                template = base/'codex'/'collaboration'/'templates'/'task_plan.md'
                template.write_text('old template', encoding='utf-8')
                self.assertFalse(setup.verify(hosts))
                with self.assertRaises(RuntimeError): setup.install(hosts,False)
                self.assertEqual(first.read_text(encoding='utf-8'),'old instruction')
                self.assertEqual(module.read_text(encoding='utf-8'), 'old module')
                self.assertEqual(template.read_text(encoding='utf-8'), 'old template')
                setup.install(hosts,True)
                self.assertTrue(setup.verify(hosts))
                receipt=json.loads((base/'codex'/'collaboration'/'install-receipt.json').read_text(encoding='utf-8'))
                backup=next(Path(b) for d,b in receipt['backups'] if d==str(first))
                self.assertEqual(backup.read_text(encoding='utf-8'),'old instruction')
                self.assertEqual(receipt['version'], '2.0')
                module_backup = next(Path(b) for d,b in receipt['backups'] if d == str(module))
                self.assertEqual(module_backup.read_text(encoding='utf-8'), 'old module')
                template_backup = next(Path(b) for d,b in receipt['backups'] if d == str(template.parent))
                self.assertEqual((template_backup/'task_plan.md').read_text(encoding='utf-8'), 'old template')
                self.assertIn(str(module), receipt['installed'])
                module.unlink()
                self.assertFalse(setup.verify(hosts))

    def test_upgrade_v1_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp); cache = base/'cache'; cache.mkdir()
            (cache/'revisions.json').write_text('{}', encoding='utf-8')
            config = base/'codex'; collab = config/'collaboration'; collab.mkdir(parents=True)
            instruction = config/'AGENTS.md'; instruction.write_text('v1', encoding='utf-8')
            (collab/'WORKFLOW.md').write_text('v1 workflow', encoding='utf-8')
            (collab/'install-receipt.json').write_text('{"version":"1.0"}', encoding='utf-8')
            # Files not owned by the kit must survive the upgrade.
            custom = collab/'custom.md'; custom.write_text('keep', encoding='utf-8')
            with patch.object(setup, 'CACHE', cache), patch.object(setup, 'NAMES', []), patch.object(setup, 'read_sources', return_value={}), patch.object(setup, 'targets', return_value=(config, instruction, base/'skills')):
                with self.assertRaises(RuntimeError): setup.install(['codex'], False)
                self.assertEqual(instruction.read_text(encoding='utf-8'), 'v1')
                self.assertFalse((collab/'workflow').exists())
                setup.install(['codex'], True)
                self.assertTrue(setup.verify(['codex']))
                self.assertEqual(custom.read_text(encoding='utf-8'), 'keep')
                receipt = json.loads((collab/'install-receipt.json').read_text(encoding='utf-8'))
                self.assertEqual(receipt['version'], '2.0')
                previous = list((config/'collaboration-backups').glob('*/previous-receipt.json'))
                self.assertEqual(len(previous), 1)
                self.assertEqual(json.loads(previous[0].read_text(encoding='utf-8'))['version'], '1.0')

    def test_override_blocks_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); (base/'AGENTS.override.md').write_text('custom')
            with patch.object(setup,'read_sources',return_value={}), patch.object(setup,'targets',return_value=(base,base/'AGENTS.md',base/'skills')):
                with self.assertRaises(RuntimeError): setup.install(['codex'],False)
            self.assertFalse((base/'AGENTS.md').exists())

if __name__=='__main__': unittest.main()
