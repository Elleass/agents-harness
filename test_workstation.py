from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest

import workstation as w


class WorkstationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.oc = self.root / "oc"
        self.ov = self.root / "ov"
        self.oc.mkdir()
        self.ov.mkdir()
        self.cfg = self.ov / "ovcli.conf"
        self.original = {"api_key": "SYNTHETIC-DEMO-NOT-A-KEY", "url": "http://localhost:1933",
                         "plugin": {"opencode": {"autoCapture": True, "other": 12}}}
        self.cfg.write_text(json.dumps(self.original), encoding="utf-8")

    def run_action(self, action, *more):
        output = io.StringIO()
        with redirect_stdout(output):
            code = w.main([action, "--opencode-root", str(self.oc), "--ov-home", str(self.ov), *more])
        self.assertNotIn(self.original["api_key"], output.getvalue())
        return code, output.getvalue()

    def test_apply_preserves_secrets_and_unrelated_settings_no_output(self):
        before = self.cfg.read_bytes()
        code, _ = self.run_action("apply-mcp-only")
        self.assertEqual(code, 0)
        data = json.loads(self.cfg.read_text())
        self.assertEqual(data["api_key"], self.original["api_key"])
        self.assertEqual(data["plugin"]["opencode"]["other"], 12)
        for k,v in w.MCP_ONLY.items():
            self.assertIs(data["plugin"]["opencode"][k], v)
        backups = list(self.ov.glob("*.harness-backup-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), before)
        self.assertEqual(self.run_action("apply-mcp-only")[0], 0)
        self.assertEqual(len(list(self.ov.glob("*.harness-backup-*"))), 1)

    def test_audit_no_mutation_and_no_credential_readout(self):
        before = self.cfg.read_bytes()
        code, result = self.run_action("audit")
        self.assertEqual(code, 0)
        self.assertIn("autoCapture: CHECK", result)
        self.assertEqual(self.cfg.read_bytes(), before)

    def test_guard_does_not_overwrite_without_approval(self):
        self.assertEqual(self.run_action("install-guard")[0], 0)
        dst = self.oc / "plugins" / w.GUARD_NAME
        self.assertEqual(dst.read_bytes(), (w.ROOT/"runtime"/"harness-guard.mjs").read_bytes())
        dst.write_text("custom")
        self.assertEqual(self.run_action("install-guard")[0], 1)
        self.assertEqual(dst.read_text(), "custom")
        self.assertEqual(self.run_action("install-guard", "--replace")[0], 0)
        backups = list((self.oc/"collaboration-backups").rglob(w.GUARD_NAME))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_text(), "custom")

    def test_worker_migration_preserves_frontmatter_and_backup(self):
        agents = self.oc / "agents"
        agents.mkdir()
        dst = agents / "local-worker.md"
        header = b"---\r\nmodel: local/demo\r\npermissions:\r\n  test: keep\r\n---\r\n"
        original = header + b"\r\nold custom body\r\n"
        dst.write_bytes(original)
        self.assertEqual(self.run_action("migrate-worker")[0], 0)
        self.assertTrue(dst.read_bytes().startswith(header))
        self.assertNotIn(b"old custom body", dst.read_bytes())
        self.assertIn(b"STATUS: DONE", dst.read_bytes())
        backups = list((self.oc/"collaboration-backups").rglob("local-worker.md"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), original)
        self.assertEqual(self.run_action("migrate-worker")[0], 0)
        self.assertEqual(len(list((self.oc/"collaboration-backups").rglob("local-worker.md"))), 1)

    def test_invalid_worker_frontmatter_never_touched(self):
        (self.oc/"agents").mkdir()
        dst = self.oc/"agents"/"local-worker.md"
        dst.write_text("custom")
        self.assertEqual(self.run_action("migrate-worker")[0], 1)
        self.assertEqual(dst.read_text(), "custom")

    def test_quarantine_keeps_unrelated_and_backups(self):
        skills = self.oc / "skills"
        for name in ("scope-discipline", "safe-shell"):
            (skills/name).mkdir(parents=True)
            (skills/name/"SKILL.md").write_text(name)
        self.assertEqual(self.run_action("quarantine-overlap")[0], 0)
        self.assertFalse((skills/"scope-discipline").exists())
        self.assertTrue((skills/"safe-shell").exists())
        copies = list((self.oc/"collaboration-backups").rglob("SKILL.md"))
        self.assertEqual(len(copies), 1)
        self.assertEqual(copies[0].read_text(), "scope-discipline")

    def test_symlink_refused(self):
        outside = self.root/"outside"
        outside.mkdir()
        try:
            (self.oc/"plugins").symlink_to(outside, target_is_directory=True)
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertEqual(self.run_action("install-guard")[0], 1)
        self.assertEqual(list(outside.iterdir()), [])

    def test_invalid_config_unchanged(self):
        self.cfg.write_text('{"plugin": []}')
        before = self.cfg.read_bytes()
        self.assertEqual(self.run_action("apply-mcp-only")[0], 1)
        self.assertEqual(self.cfg.read_bytes(), before)
        self.assertEqual(list(self.ov.glob("*.harness-backup-*")), [])


if __name__ == "__main__":
    unittest.main()
