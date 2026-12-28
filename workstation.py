#!/usr/bin/env python3
"""Opt-in OpenCode workstation migration. No network, no secret values in output."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile

ROOT = Path(__file__).resolve().parent
MCP_ONLY = {
    "mcpEnabled": True,
    "autoCapture": False,
    "autoRecall": False,
    "noAutoInject": True,
    "repoContext": False,
    "skipSubagentSessions": True,
}
OVERLAP = ("proportional-planning", "scope-discipline", "evidence-before-done",
           "ground-claims", "diff-review")
GUARD_NAME = "agents-harness-guard.js"


def stamp():
    return dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")


def checked(path):
    """Refuse symlinks/junctions, including path ancestors."""
    path = Path(path).expanduser().absolute()
    for part in (path, *path.parents):
        if part.is_symlink() or getattr(part, "is_junction", lambda: False)():
            raise ValueError("Refusing symlink/junction in a managed path")
    return path


def load_object(path):
    path = checked(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        # Never output JSON parser snippets or configuration values.
        raise ValueError("Configuration missing, inaccessible or not valid JSON") from None
    if not isinstance(data, dict):
        raise ValueError("Configuration must be a JSON object")
    return data


def plugin_settings(data, create=False):
    if create:
        plugin = data.setdefault("plugin", {})
        if not isinstance(plugin, dict):
            raise ValueError("plugin must be an object")
        oc = plugin.setdefault("opencode", {})
    else:
        plugin = data.get("plugin", {})
        if not isinstance(plugin, dict):
            raise ValueError("plugin must be an object")
        oc = plugin.get("opencode", {})
    if not isinstance(oc, dict):
        raise ValueError("plugin.opencode must be an object")
    return oc


def atomic_replace(path, raw, *, expected=None):
    """Write within the same private directory; refuse concurrent edit."""
    path = checked(path)
    existing = path.exists()
    if expected is not None and (not existing or path.read_bytes() != expected):
        raise ValueError("Target changed during preflight; retry after review")
    if expected is None and existing:
        raise ValueError("Target already exists; refusing to overwrite")
    mode = stat.S_IMODE(path.stat().st_mode) if existing else 0o600
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".harness-", dir=path.parent)
    temp = Path(name)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temp, mode)
        if expected is not None and (not path.exists() or path.read_bytes() != expected):
            raise ValueError("Target changed during write; refusing replacement")
        if expected is None:
            # Link an already complete file exclusively; refuse safely if the
            # filesystem cannot support it. Never create a partial plugin.
            os.link(temp, path)
        else:
            os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def private_backup(path, raw):
    # Exclusive restrictive creation, not chmod after exposing the contents.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def apply_mcp_only(ov_home):
    path = checked(ov_home / "ovcli.conf")
    before = path.read_bytes()
    obj = load_object(path)
    oc = plugin_settings(obj, create=True)
    if all(oc.get(k) is v for k, v in MCP_ONLY.items()):
        print("OpenViking MCP-only settings already match; nothing changed.")
        return
    oc.update(MCP_ONLY)
    backup = checked(path.with_name(path.name + ".harness-backup-" + stamp()))
    if backup.exists():
        raise ValueError("Backup collision")
    # Keep credential-bearing backup in the SAME operator-controlled directory.
    # This file must never be copied into an export/archive or repository.
    private_backup(backup, before)
    atomic_replace(path, (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode(), expected=before)
    print("MCP-only switches set; other JSON fields preserved.")
    print("Private backup created next to ovcli.conf. Do not upload it. Restart OpenCode; check effective overrides.")


def audit(oc_root, ov_home):
    print("== OpenViking settings (values of credentials are never displayed) ==")
    try:
        data = load_object(ov_home / "ovcli.conf")
        oc = plugin_settings(data)
        for k, v in MCP_ONLY.items():
            label = "OK" if oc.get(k) is v else "CHECK: expected " + str(v).lower()
            print(f"{k}: {label}")
    except ValueError as exc:
        print("CHECK:", str(exc))
    if any(k.startswith("OPENVIKING_") for k in os.environ):
        print("CHECK: OPENVIKING_* environment overrides exist (values withheld).")
    print("CHECK: workspace overrides may also affect effective settings; verify in a new session.")
    print("CHECK: sealing switches alone do not prove tool-output redaction.")
    print("CHECK: local embedding/server does not prove local VLM processing; approve processing backend.")
    print("== Credential-bearing file indicators (existence only) ==")
    for label, p in (
        ("OpenCode secrets directory", oc_root / "secrets"),
        ("OpenCode account credentials", oc_root / "antigravity-accounts.json"),
        ("OpenViking Codex credentials", ov_home / "codex_auth.json"),
        ("OpenViking client config", ov_home / "ovcli.conf"),
    ):
        if p.exists() or p.is_symlink():
            print(f"EXCLUDE FROM EXPORT: {label}")
    print("Exclude configuration backups, full logs, databases, hook state and raw sessions from exports; redact configuration first.")
    print("== Optional guard ==")
    target = checked(oc_root / "plugins" / GUARD_NAME)
    source = ROOT / "runtime" / "harness-guard.mjs"
    if target.is_file() and target.read_bytes() == source.read_bytes():
        print("OK: guard matches repository; runtime activation still needs a test.")
    else:
        print("CHECK: guard missing or differs.")
    print("== Optional overlapping skills ==")
    for name in OVERLAP:
        if (oc_root / "skills" / name).exists() or (oc_root / "skills" / name).is_symlink():
            print(f"REVIEW: {name}")
    print("Review other client skill discovery roots separately. No files changed.")


def install_guard(oc_root, replace=False):
    target = checked(oc_root / "plugins" / GUARD_NAME)
    raw = (ROOT / "runtime" / "harness-guard.mjs").read_bytes()
    before = target.read_bytes() if target.exists() else None
    if before == raw:
        print("Guard already matches.")
        return
    if before is not None:
        if not replace:
            raise ValueError("Guard differs; inspect it first or use --replace")
        backup = checked(oc_root / "collaboration-backups" / ("guard-" + stamp()) / GUARD_NAME)
        backup.parent.mkdir(parents=True, exist_ok=True)
        private_backup(backup, before)
    atomic_replace(target, raw, expected=before)
    print("Guard installed. Restart OpenCode V2; run the isolated benchmarks. No native permissions changed.")


def migrate_worker(oc_root):
    """Replace only the prompt body; never regenerate local YAML permissions."""
    target = checked(oc_root / "agents" / "local-worker.md")
    before = target.read_bytes()
    lines = before.splitlines(keepends=True)
    if not lines or lines[0].removeprefix(b"\xef\xbb\xbf").strip() != b"---":
        raise ValueError("Existing local-worker needs YAML frontmatter; inspect manually")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == b"---"), None)
    if end is None:
        raise ValueError("Unclosed frontmatter")
    front = b"".join(lines[:end+1])
    nl = b"\r\n" if b"\r\n" in lines[0] else b"\n"
    if not front.endswith(b"\n"):
        front += nl
    body = (ROOT / "instructions" / "local-worker.md").read_bytes().replace(b"\r\n", b"\n").replace(b"\n", nl)
    raw = front + nl + body
    if raw == before:
        print("Worker body already matches; frontmatter unchanged.")
        return
    backup = checked(oc_root / "collaboration-backups" / ("worker-" + stamp()) / "local-worker.md")
    backup.parent.mkdir(parents=True, exist_ok=True)
    private_backup(backup, before)
    atomic_replace(target, raw, expected=before)
    print("Worker prompt updated; existing YAML frontmatter preserved, including model and permissions. Review backup locally.")


def quarantine_overlap(oc_root):
    root = checked(oc_root / "skills")
    backup = checked(oc_root / "collaboration-backups" / ("skill-overlap-" + stamp()))
    moves = []
    for name in OVERLAP:
        source = checked(root / name)
        if source.exists():
            if not source.is_dir() or any(
                p.is_symlink() or getattr(p, "is_junction", lambda: False)()
                for p in source.rglob("*")
            ):
                raise ValueError("A candidate contains a non-directory or link; review manually")
            target = checked(backup / name)
            if target.exists():
                raise ValueError("Backup collision")
            moves.append((source, target))
    if not moves:
        print("No selected duplicate skills present.")
        return
    backup.mkdir(parents=True, exist_ok=False)
    moved = []
    try:
        for source, target in moves:
            shutil.move(str(source), str(target))
            moved.append((source, target))
    except Exception:
        for source, target in reversed(moved):
            if not source.exists():
                shutil.move(str(target), str(source))
        raise
    print("Quarantined (restore the selected folders from the backup to skills/ if needed):")
    for source, _ in moves:
        print(source.name)
    print("Backup:", backup)
    print("Restart client. Other skill discovery roots are not changed.")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["audit", "apply-mcp-only", "install-guard", "migrate-worker", "quarantine-overlap"])
    p.add_argument("--opencode-root", type=Path, default=Path(os.environ.get("XDG_CONFIG_HOME") or Path.home()/".config")/"opencode")
    p.add_argument("--ov-home", type=Path, default=Path.home()/".openviking")
    p.add_argument("--replace", action="store_true", help="Replace a differing guard after backing it up")
    a = p.parse_args(argv)
    if a.replace and a.action != "install-guard":
        p.error("--replace is only for install-guard")
    try:
        oc_root, ov_home = checked(a.opencode_root), checked(a.ov_home)
        if a.action == "audit":
            audit(oc_root, ov_home)
        elif a.action == "apply-mcp-only":
            apply_mcp_only(ov_home)
        elif a.action == "install-guard":
            install_guard(oc_root, a.replace)
        elif a.action == "migrate-worker":
            migrate_worker(oc_root)
        else:
            quarantine_overlap(oc_root)
        return 0
    except (OSError, ValueError):
        # Error text from filesystem or JSON can contain sensitive paths/values.
        print("ERROR: operation refused or failed; check file existence, permissions, format and backup state locally.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
