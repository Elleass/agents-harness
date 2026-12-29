import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from workers import agy


class ImplementerTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git('init', '-q')
        self.git('config', 'user.name', 'Test')
        self.git('config', 'user.email', 'test@example.invalid')
        (self.root/'src').mkdir()
        (self.root/'src'/'main.py').write_text('value = 1\n', encoding='utf-8')
        (self.root/'AGENTS.md').write_text('Project instructions\n', encoding='utf-8')
        (self.root/'.gitignore').write_text('ignored/\n', encoding='utf-8')
        self.git('add', '.')
        self.git('commit', '-qm', 'base')
        self.revision = self.git('rev-parse', 'HEAD').decode().strip()

    def git(self, *args, data=None):
        return subprocess.run(['git', *args], cwd=self.root, input=data,
                              capture_output=True, check=True).stdout

    def execute(self, fake, **overrides):
        args = dict(root=self.root, revision=self.revision, task='Set value to 2',
                    read=['AGENTS.md'], write=['src/main.py'], allow_external=True)
        args.update(overrides)
        with patch.object(agy, 'invoke_agy', side_effect=fake) as invoke:
            result = agy.run_task(**args)
            invoke.assert_called_once()
            return result

    @staticmethod
    def metadata():
        return {'response': 'Changed value', 'usage': {'input_tokens': 100, 'output_tokens': 20},
                'duration_seconds': 1.2, 'diagnostics_present': False}

    def change(self, work, model, prompt, timeout):
        self.assertEqual(model, agy.DEFAULT_MODEL)
        self.assertIn('src/main.py', prompt)
        self.assertTrue((work/'AGENTS.md').is_file())
        self.assertFalse((work/'.git').exists())
        self.assertFalse((work/'.gitignore').exists())
        (work/'src'/'main.py').write_text('value = 2\n', encoding='utf-8')
        return self.metadata()

    def test_patch_for_existing_file_and_original_unchanged(self):
        result = self.execute(self.change)
        self.assertEqual(result['status'], 'PATCH_READY')
        self.assertEqual(result['changed_files'], ['src/main.py'])
        self.assertEqual(result['usage']['input_tokens'], 100)
        self.assertEqual(self.git('status', '--porcelain'), b'')
        self.assertEqual((self.root/'src'/'main.py').read_text(), 'value = 1\n')
        self.git('apply', '-p2', '-', data=result['patch'].encode())
        self.assertEqual((self.root/'src'/'main.py').read_text(), 'value = 2\n')

    def test_new_file(self):
        def fake(work, *args):
            (work/'tests'/'test_main.py').write_text('assert True\n', encoding='utf-8')
            return self.metadata()
        result = self.execute(fake, write=['tests/test_main.py'])
        self.assertEqual(result['changed_files'], ['tests/test_main.py'])
        self.assertFalse((self.root/'tests').exists())
        self.git('apply', '-p2', '-', data=result['patch'].encode())
        self.assertEqual((self.root/'tests'/'test_main.py').read_text(), 'assert True\n')

    def test_read_only_file_and_unexpected_file_rejected(self):
        for path in ('AGENTS.md', 'unexpected.py'):
            def fake(work, *args):
                (work/path).write_text('not allowed', encoding='utf-8')
                return self.metadata()
            with self.subTest(path=path), self.assertRaisesRegex(RuntimeError, 'outside'):
                self.execute(fake)
            self.assertEqual(self.git('status', '--porcelain'), b'')

    def test_deletion_rejected(self):
        def fake(work, *args):
            (work/'src'/'main.py').unlink()
            return self.metadata()
        with self.assertRaisesRegex(RuntimeError, 'deleted'):
            self.execute(fake)

    def test_baseline_modified_rejected(self):
        def fake(work, *args):
            (work.parent/'baseline'/'src'/'main.py').write_text('tampered')
            return self.metadata()
        with self.assertRaisesRegex(RuntimeError, 'baseline'):
            self.execute(fake)

    def test_no_changes(self):
        result = self.execute(lambda *args: self.metadata())
        self.assertEqual(result['status'], 'NO_CHANGES')
        self.assertNotIn('patch', result)

    def test_invalid_requests_never_invoke_provider(self):
        cases = [
            {'allow_external': False},
            {'revision': 'wrong'},
            {'write': ['../outside']},
            {'write': ['.git/config']},
            {'write': ['.env.local']},
            {'write': ['AGENTS.md']},  # overlaps read
            {'write': ['ignored/new.py']},
            {'write': ['src']},  # directory
            {'write': ['src/main.py', 'src/main.py/child']},
            {'read': ['missing.py']},
            {'model': 'unknown'},
            {'timeout': 1801},
            {'task': ''},
        ]
        for override in cases:
            with self.subTest(override=override), patch.object(agy, 'invoke_agy') as invoke:
                args = dict(root=self.root, revision=self.revision, task='test',
                            read=['AGENTS.md'], write=['src/main.py'], allow_external=True)
                args.update(override)
                with self.assertRaises((RuntimeError, ValueError)):
                    agy.run_task(**args)
                invoke.assert_not_called()

    def test_dirty_worktree_rejected(self):
        (self.root/'src'/'main.py').write_text('uncommitted')
        with self.assertRaisesRegex(ValueError, 'clean'), patch.object(agy, 'invoke_agy') as invoke:
            agy.run_task(self.root, self.revision, 'test', [], ['src/main.py'], allow_external=True)
        invoke.assert_not_called()

    def test_changed_original_during_run_rejected(self):
        def fake(work, *args):
            (self.root/'AGENTS.md').write_text('concurrent change')
            return self.metadata()
        with self.assertRaisesRegex(ValueError, 'clean'):
            self.execute(fake)
        self.assertEqual((self.root/'AGENTS.md').read_text(), 'concurrent change')

    def test_symlink_output_rejected(self):
        def fake(work, *args):
            try:
                (work/'unexpected').symlink_to(work/'AGENTS.md')
            except (OSError, NotImplementedError):
                self.skipTest('Symlinks not available on this platform')
            return self.metadata()
        with self.assertRaisesRegex(ValueError, 'link'):
            self.execute(fake)

    def test_provider_flags_and_usage(self):
        envelope = {'status': 'SUCCESS', 'response': 'done', 'usage': {'output_tokens': 2},
                    'duration_seconds': 3}
        completed = subprocess.CompletedProcess([], 0, json.dumps(envelope).encode(), b'')
        with patch.object(agy.shutil, 'which', return_value='/fake/agy'), \
             patch.object(agy.subprocess, 'run', return_value=completed) as run:
            result = agy.invoke_agy(self.root, agy.DEFAULT_MODEL, 'prompt', 20)
        command = run.call_args.args[0]
        self.assertEqual(command, ['/fake/agy', '-p', 'prompt', '--model', agy.DEFAULT_MODEL,
                                   '--mode', 'accept-edits', '--sandbox', '--output-format', 'json',
                                   '--print-timeout', '20s'])
        self.assertEqual(run.call_args.kwargs['cwd'], self.root)
        self.assertEqual(run.call_args.kwargs['timeout'], 30)
        self.assertNotIn('shell', run.call_args.kwargs)
        self.assertEqual(result['usage'], {'output_tokens': 2})

    def test_provider_failure_never_returns_patch(self):
        for stdout, returncode in [(b'not json', 0), (b'{"status":"ERROR"}', 0),
                                   (b'{"status":"SUCCESS","response":"done"}', 1)]:
            with self.subTest(stdout=stdout, returncode=returncode), \
                 patch.object(agy.shutil, 'which', return_value='/fake/agy'), \
                 patch.object(agy.subprocess, 'run',
                              return_value=subprocess.CompletedProcess([], returncode, stdout, b'')):
                with self.assertRaises(RuntimeError):
                    agy.invoke_agy(self.root, agy.DEFAULT_MODEL, 'prompt', 20)

    def test_missing_provider_and_timeout(self):
        with patch.object(agy.shutil, 'which', return_value=None):
            with self.assertRaisesRegex(RuntimeError, 'not installed'):
                agy.invoke_agy(self.root, agy.DEFAULT_MODEL, 'prompt', 20)
        with patch.object(agy.shutil, 'which', return_value='/fake/agy'), \
             patch.object(agy.subprocess, 'run', side_effect=subprocess.TimeoutExpired('agy', 30)):
            with self.assertRaises(subprocess.TimeoutExpired):
                agy.invoke_agy(self.root, agy.DEFAULT_MODEL, 'prompt', 20)


if __name__ == '__main__':
    unittest.main()
