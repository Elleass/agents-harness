#!/usr/bin/env python3
"""Experimental AGY implementer: selected-file staging, reviewable patch, no apply."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile

MODELS = tuple(f'{family}-{effort}' for family in ('gemini-helium', 'gemini-4-hydrogen')
               for effort in ('low', 'medium', 'high', 'xhigh'))
DEFAULT_MODEL = 'gemini-helium-medium'
DENIED = {'.git', '.planning', '.knowledge', '.codex', '.claude', '.opencode', '.gemini'}


def git(root, *args, input_data=None, codes=(0,)):
    prefix = ['git', '--literal-pathspecs'] if args[0] == 'ls-files' else ['git']
    result = subprocess.run([*prefix, *args], cwd=root,
                            input=input_data, capture_output=True, check=False)
    if result.returncode not in codes:
        raise RuntimeError(f'Git {args[0]} failed ({result.returncode})')
    return result.stdout


def preflight(root, revision):
    root = root.resolve(strict=True)
    actual_root = Path(os.fsdecode(git(root, 'rev-parse', '--show-toplevel').strip())).resolve()
    if root != actual_root:
        raise ValueError('Provide the Git repository root, not a subdirectory.')
    head = git(root, 'rev-parse', 'HEAD').decode('ascii').strip()
    if revision != head:
        raise ValueError('HEAD differs from the exact approved revision.')
    if git(root, 'status', '--porcelain=v1', '-z', '--untracked-files=all'):
        raise ValueError('The experimental worker requires a clean index and worktree.')
    return root


def relative(raw):
    path = PurePosixPath(raw)
    if (not raw or not re.fullmatch(r'[A-Za-z0-9._ /-]+', raw)
            or path.is_absolute() or path.as_posix() != raw
            or not path.parts or any(p in ('.', '..') or p.endswith(('.', ' '))
                                     for p in path.parts)
            or any(p.casefold() in DENIED or p.casefold() == '.env'
                   or p.casefold().startswith('.env.') for p in path.parts)):
        raise ValueError(f'Invalid or protected relative path: {raw!r}')
    return path


def is_link(path):
    if path.is_symlink():
        return True
    try:
        attrs = getattr(path.lstat(), 'st_file_attributes', 0)
    except FileNotFoundError:
        return False
    return bool(attrs & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0x400))


def checked_path(root, relative_path):
    path = root
    for part in relative_path.parts:
        path = path / part
        if is_link(path):
            raise ValueError(f'Link/reparse point is not supported: {relative_path}')
    return path


def tracked_mode(root, name):
    records = git(root, 'ls-files', '--stage', '-z', '--', name).split(b'\0')
    records = [r for r in records if r]
    if not records:
        return None
    if len(records) != 1:
        raise ValueError(f'Ambiguous tracked path: {name}')
    metadata, path = records[0].split(b'\t', 1)
    mode, _, stage = metadata.split()
    if os.fsdecode(path) != name or mode not in (b'100644', b'100755') or stage != b'0':
        raise ValueError(f'Only regular tracked files are supported: {name}')
    return mode


def snapshot(root, paths, writable):
    result = {}
    for name in paths:
        path = checked_path(root, relative(name))
        mode = tracked_mode(root, name)
        if mode is None:
            if name not in writable or path.exists():
                raise ValueError(f'Read files must be tracked; new write files must be absent: {name}')
            if git(root, 'check-ignore', '--', name, codes=(0, 1)):
                raise ValueError(f'Ignored write path is not supported: {name}')
            continue
        if not path.is_file():
            raise ValueError(f'Not a regular file: {name}')
        data = path.read_bytes()
        qualify_text(data, name)
        result[name] = (data, stat.S_IMODE(path.stat().st_mode))
    return result


def qualify_text(data, name):
    if b'\0' in data:
        raise ValueError(f'Binary file is not supported: {name}')
    try:
        data.decode('utf-8')
    except UnicodeDecodeError as exc:
        raise ValueError(f'Only UTF-8 files are supported: {name}') from exc


def write_snapshot(directory, files):
    directory.mkdir()
    for name, (content, mode) in files.items():
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        path.chmod(mode)


def inventory(directory):
    if is_link(directory) or not directory.is_dir():
        raise ValueError('Worker root was replaced.')
    result = {}
    for root, dirs, names in os.walk(directory, followlinks=False):
        for name in dirs + names:
            path = Path(root) / name
            if is_link(path):
                raise ValueError(f'Worker produced a link: {path.relative_to(directory)}')
        for name in names:
            path = Path(root) / name
            rel = path.relative_to(directory).as_posix()
            st = path.lstat()
            if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
                raise ValueError(f'Worker produced a non-regular or hard-linked file: {rel}')
            data = path.read_bytes()
            qualify_text(data, rel)
            result[rel] = (data, stat.S_IMODE(st.st_mode))
    return result


def make_prompt(task, read, write):
    # Installed alongside this script; also supports invocation from the source checkout.
    folder = Path(__file__).resolve().parent
    definitions = folder if (folder/'implementation-contract.md').is_file() else folder.parent/'agents'
    contract = (definitions/'implementation-contract.md').read_text(encoding='utf-8')
    role = (definitions/'implementer.md').read_text(encoding='utf-8')
    return (contract + '\n' + role + '\nApproved read-only paths: ' + json.dumps(read)
            + '\nApproved write paths: ' + json.dumps(write)
            + '\nApproved task and acceptance criteria:\n' + task)


def invoke_agy(work, model, prompt, timeout):
    executable = shutil.which('agy')
    if not executable:
        raise RuntimeError('AGY CLI is not installed or not on PATH.')
    # Never use shell=True, permission bypass, auth changes, or an automatic retry.
    command = [executable, '-p', prompt, '--model', model, '--mode', 'accept-edits',
               '--sandbox', '--output-format', 'json', '--print-timeout', f'{timeout}s']
    result = subprocess.run(command, cwd=work, capture_output=True,
                            timeout=timeout + 10, check=False)
    try:
        envelope = json.loads(result.stdout.decode('utf-8-sig'))
    except (ValueError, UnicodeError) as exc:
        raise RuntimeError('AGY did not return a valid JSON envelope.') from exc
    if not isinstance(envelope, dict) or result.returncode or envelope.get('status') != 'SUCCESS':
        raise RuntimeError(f'AGY failed or did not complete successfully (exit {result.returncode}).')
    if not isinstance(envelope.get('response'), str):
        raise RuntimeError('AGY response is missing.')
    usage = envelope.get('usage')
    if usage is not None and not isinstance(usage, dict):
        raise RuntimeError('AGY usage has an unexpected format.')
    # Headless mode can soft-deny tools and still report SUCCESS. Never treat a
    # successful CLI exit or a model claim as evidence that the task is correct.
    return {'response': envelope['response'], 'usage': usage,
            'duration_seconds': envelope.get('duration_seconds'),
            'conversation_id': envelope.get('conversation_id'),
            'diagnostics_present': bool(result.stderr.strip())}


def run_task(root, revision, task, read, write, model=DEFAULT_MODEL, timeout=600,
             allow_external=False):
    if not allow_external:
        raise ValueError('Explicit approval to send the selected files/task to Google is required.')
    if not task.strip() or len(task) > 8000 or model not in MODELS or not 1 <= timeout <= 1800:
        raise ValueError('Invalid task, model or timeout (1-1800 seconds).')
    if not write:
        raise ValueError('At least one exact write path is required.')
    paths = [*read, *write]
    paths = [relative(p).as_posix() for p in paths]
    if len({p.casefold() for p in paths}) != len(paths):
        raise ValueError('Read/write lists must be distinct (including case).')
    folded = {p.casefold() for p in paths}
    if any(parent.as_posix().casefold() in folded for p in paths for parent in PurePosixPath(p).parents):
        raise ValueError('File paths must not be ancestors of other file paths.')
    root = preflight(Path(root), revision)
    before = snapshot(root, paths, set(write))
    prompt = make_prompt(task, read, write)
    if len(prompt) > 16000:
        raise ValueError('Combined prompt too long; narrow the task and file list.')
    with tempfile.TemporaryDirectory(prefix='harness-implementer-') as tmp:
        temp = Path(tmp)
        base, work = temp/'baseline', temp/'work'
        write_snapshot(base, before)
        write_snapshot(work, before)
        for name in write:
            (work/name).parent.mkdir(parents=True, exist_ok=True)
        metadata = invoke_agy(work, model, prompt, timeout)
        # Compare baseline against memory, not just against worker-visible disk.
        if inventory(base) != before:
            raise RuntimeError('The worker baseline was modified.')
        after = inventory(work)
        changed = sorted(name for name in set(before) | set(after)
                         if before.get(name) != after.get(name))
        if set(changed) - set(write):
            raise RuntimeError('Worker changed paths outside the approved write list.')
        if set(before) - set(after):
            raise RuntimeError('Worker deleted files; deletion is not supported.')
        if any(before[name][1] != after[name][1] for name in before):
            raise RuntimeError('Worker changed file permissions.')
        if any(after[name][1] & 0o111 for name in set(after)-set(before)):
            raise RuntimeError('New executable files are not supported.')
        root = preflight(root, revision)
        if snapshot(root, paths, set(write)) != before:
            raise RuntimeError('Original selected files changed during execution.')
        if not changed:
            return {'status': 'NO_CHANGES', 'model': model, 'revision': revision,
                    'changed_files': [], **metadata}
        patch = git(temp, 'diff', '--no-index', '--binary', '--no-ext-diff', '--no-textconv',
                    '--no-renames', '--src-prefix=a/', '--dst-prefix=b/',
                    '--', 'baseline', 'work', codes=(0, 1))
        if not patch:
            raise RuntimeError('Worker produced changes without a reviewable patch.')
        # Patch paths are a/baseline/<file>, b/work/<file>; strip two components.
        git(root, 'apply', '--check', '-p2', '-', input_data=patch)
        return {'status': 'PATCH_READY', 'model': model, 'revision': revision,
                'changed_files': changed, 'patch': patch.decode('utf-8'), **metadata}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True, type=Path)
    parser.add_argument('--revision', required=True, help='Exact current HEAD SHA')
    parser.add_argument('--task', required=True, help='Approved bounded task with acceptance criteria')
    parser.add_argument('--read', action='append', default=[], metavar='PATH')
    parser.add_argument('--write', action='append', required=True, metavar='PATH')
    parser.add_argument('--model', choices=MODELS, default=DEFAULT_MODEL)
    parser.add_argument('--timeout', type=int, default=600, help='AGY timeout in seconds (1-1800)')
    parser.add_argument('--allow-external', action='store_true',
                        help='Confirm the selected task and files may be sent to Google')
    args = parser.parse_args(argv)
    try:
        result = run_task(args.repo, args.revision, args.task, args.read, args.write,
                          args.model, args.timeout, args.allow_external)
    except (ValueError, RuntimeError, OSError, subprocess.TimeoutExpired) as exc:
        # Don't leak raw subprocess output or the prompt on errors.
        message = 'AGY timed out.' if isinstance(exc, subprocess.TimeoutExpired) else str(exc)
        print(json.dumps({'status': 'ERROR', 'error': message}, ensure_ascii=True))
        return 1
    print(json.dumps(result, ensure_ascii=True))
    return 0 if result['status'] == 'PATCH_READY' else 2


if __name__ == '__main__':
    sys.exit(main())
