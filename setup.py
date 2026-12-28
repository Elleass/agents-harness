#!/usr/bin/env python3
"""Selective installer. Does not execute upstream hooks, scripts or package installers."""
import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import agent_setup
import domain_profiles

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / '.sources'
SOURCES = json.loads((ROOT / 'sources.json').read_text(encoding='utf-8'))
NAMES = [name for spec in SOURCES.values() for name in spec['skills']]
VERSION = '2.4.0'
RETIRED = ('ce-work',)
HOSTS = ('codex', 'claude', 'opencode')
# Explicit list: only files owned by this kit are replaced.
MODULES = ('WORKFLOW.md', 'mentoring.md', 'skill-routing.md', 'agent-routing.md',
           'workflow/planning.md', 'workflow/task-allocation.md', 'workflow/verification.md',
           'openviking-memory.md', 'local-worker.md')
TEMPLATES = ('task_plan.md', 'findings.md', 'progress.md')


def run(*args, cwd=None):
    return subprocess.check_output(args, cwd=cwd, text=True, encoding='utf-8', errors='replace').strip()


def prepare():
    CACHE.mkdir(exist_ok=True)
    lock = {}
    for key, spec in SOURCES.items():
        repo = CACHE / key
        if not repo.exists():
            subprocess.run(['git', 'clone', '--depth', '1', spec['url'], str(repo)], check=True)
        if run('git', 'remote', 'get-url', 'origin', cwd=repo) != spec['url']:
            raise RuntimeError(f'Nieoczekiwany remote: {repo}')
        if run('git', 'status', '--porcelain', cwd=repo):
            raise RuntimeError(f'Zmodyfikowane źródła: {repo}')
        lock[key] = run('git', 'rev-parse', 'HEAD', cwd=repo)
    (CACHE / 'revisions.json').write_text(json.dumps(lock, indent=2)+'\n', encoding='utf-8')
    print('Źródła pobrane. Przejrzyj SKILL.md, skrypty i .sources/revisions.json przed install.')


def read_sources():
    lock = json.loads((CACHE / 'revisions.json').read_text(encoding='utf-8'))
    result = {}
    for key, spec in SOURCES.items():
        if key not in lock:
            raise RuntimeError(f'Brak rewizji {key}; uruchom prepare i przejrzyj źródła.')
        repo = CACHE / key
        if run('git', 'remote', 'get-url', 'origin', cwd=repo) != spec['url'] or run('git', 'rev-parse', 'HEAD', cwd=repo) != lock[key] or run('git', 'status', '--porcelain', cwd=repo):
            raise RuntimeError(f'Źródło zmieniło się od prepare: {repo}')
        for name in spec['skills']:
            # Prefer canonical directories. Some plugin repos include compatibility links.
            candidates = [p for p in repo.rglob('SKILL.md') if p.parent.name == name and not p.is_symlink() and not p.parent.is_symlink()]
            candidates = [p for p in candidates if re.search(r'^name:\s*[\"\']?'+re.escape(name)+r'[\"\']?\s*$', p.read_text(encoding='utf-8-sig'), re.M)]
            if key == 'planning-with-files':
                candidates = [p for p in candidates if p.parent == repo/'skills'/name]
            elif key in ('compound-engineering', 'ecc'):
                candidates = [p for p in candidates if p.parent == repo/'skills'/name]
            elif key == 'visual-explainer':
                candidates = [p for p in candidates if p.parent == repo/'plugins'/name]
            if len(candidates) != 1:
                raise RuntimeError(f'Nie można jednoznacznie znaleźć {name}: {candidates}')
            result[name] = candidates[0].parent
    return result


def neutralize_frontmatter(path):
    # Only remove top-level hook/tool-preapproval metadata. Preserve all body text.
    raw = path.read_text(encoding='utf-8-sig')
    lines = raw.splitlines(keepends=True)
    if not lines or lines[0].strip() != '---':
        raise RuntimeError(f'Brak frontmatter: {path}')
    end = next((i for i in range(1,len(lines)) if lines[i].strip() == '---'), None)
    if end is None:
        raise RuntimeError(f'Niepełny frontmatter: {path}')
    out = [lines[0]]
    skip = False
    for line in lines[1:end]:
        top = re.match(r'^([A-Za-z][A-Za-z0-9_-]*):', line)
        if top:
            skip = top.group(1) in {'hooks', 'allowed-tools'}
        if not skip:
            out.append(line)
    out.extend(lines[end:])
    path.write_text(''.join(out), encoding='utf-8')


def skill_copy(src, dst):
    # Reject real symbolic links rather than copy outside the selected skill.
    for p in src.rglob('*'):
        if p.is_symlink():
            raise RuntimeError(f'Symbolic link requires manual review: {p}')
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('.git','__pycache__','.DS_Store'))
    neutralize_frontmatter(dst/'SKILL.md')


def targets(host):
    home = Path.home()
    if host == 'codex':
        config = Path(os.environ.get('CODEX_HOME', home/'.codex')).expanduser()
        return config, config/'AGENTS.md', home/'.agents'/'skills'
    if host == 'claude':
        config = Path(os.environ.get('CLAUDE_CONFIG_DIR', home/'.claude')).expanduser()
        return config, config/'CLAUDE.md', config/'skills'
    if host == 'opencode':
        config = Path(os.environ.get('XDG_CONFIG_HOME') or home/'.config').expanduser()/'opencode'
        return config, config/'AGENTS.md', config/'skills'
    raise ValueError(f'Nieznany host: {host}')


def split_frontmatter(raw):
    lines = raw.splitlines(keepends=True)
    if not lines or lines[0].removeprefix(b'\xef\xbb\xbf').strip() != b'---':
        raise RuntimeError('Brak frontmatter OpenCode; wymagany ręczny przegląd.')
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == b'---'), None)
    if end is None:
        raise RuntimeError('Niepełny frontmatter OpenCode; wymagany ręczny przegląd.')
    return b''.join(lines[:end+1]), b''.join(lines[end+1:])


def preserve_frontmatter(original, generated):
    head, _ = split_frontmatter(original)
    _, body = split_frontmatter(generated)
    nl = b'\r\n' if b'\r\n' in head.splitlines(keepends=True)[0] else b'\n'
    if not head.endswith(b'\n'):
        head += nl
    return head + body.replace(b'\r\n', b'\n').replace(b'\n', nl)


def install(hosts, replace, opencode_v1=False, preserve_opencode_frontmatter=False):
    sources = read_sources()
    with tempfile.TemporaryDirectory(prefix='agent-workflow-stage-') as tmp:
        stage = Path(tmp)
        for name, src in sources.items():
            skill_copy(src, stage/name)
        stamp = dt.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        copies = []
        retired = []
        configs = [targets(host)[0].resolve() for host in hosts]
        if len(set(configs)) != len(configs):
            raise RuntimeError('Wybrane hosty mają wspólny katalog konfiguracji; uzgodnij ręcznie.')
        for host in hosts:
            cfg, instruction, skills = targets(host)
            if host == 'codex' and (cfg/'AGENTS.override.md').exists():
                raise RuntimeError(f'Aktywny override wymaga ręcznego uzgodnienia: {cfg / "AGENTS.override.md"}')
            receipt = cfg/'collaboration'/'install-receipt.json'
            if receipt.is_symlink():
                raise RuntimeError(f'Receipt jest symlinkiem: {receipt}')
            owned = set()
            if receipt.is_file():
                owned = {Path(path).resolve() for path in json.loads(receipt.read_text(encoding='utf-8')).get('installed', [])}
            for name in RETIRED:
                dst = skills/name
                if dst.exists() or dst.is_symlink():
                    if dst.resolve() in owned and not dst.is_symlink():
                        retired.append((None, dst, cfg))
                    else:
                        print(f'UWAGA: wycofany skill poza własnością kitu, usuń ręcznie po przeglądzie: {dst}')
            copies.append((ROOT/'instructions'/'AGENTS.md', instruction, cfg))
            for filename, text in agent_setup.global_agents(host, opencode_v1):
                src = stage/'agents'/host/filename
                src.parent.mkdir(parents=True, exist_ok=True)
                dst = cfg/'agents'/filename
                if host == 'opencode' and preserve_opencode_frontmatter and (dst.exists() or dst.is_symlink()):
                    if dst.is_symlink() or not dst.is_file():
                        raise RuntimeError('Nieprawidłowa definicja OpenCode; wymagany ręczny przegląd.')
                    src.write_bytes(preserve_frontmatter(dst.read_bytes(), text.encode('utf-8')))
                else:
                    src.write_text(text, encoding='utf-8', newline='\n')
                copies.append((src, dst, cfg))
            for name in MODULES:
                copies.append((ROOT/'instructions'/name, cfg/'collaboration'/name, cfg))
            copies.append((ROOT/'templates', cfg/'collaboration'/'templates', cfg))
            copies.append((CACHE/'revisions.json', cfg/'collaboration'/'revisions.json', cfg))
            for name in NAMES:
                copies.append((stage/name, skills/name, cfg))
                if host == 'codex' and (cfg/'skills'/name).exists() and cfg/'skills' != skills:
                    print(f'UWAGA: możliwy duplikat w starszej ścieżce {cfg / "skills" / name}')
        operations = copies + retired
        destinations = [dst.resolve() for _,dst,_ in operations]
        if len(set(destinations)) != len(destinations):
            raise RuntimeError('Nakładające się ścieżki instalacji; uzgodnij ręcznie.')
        collisions = [dst for _,dst,_ in operations if dst.exists() or dst.is_symlink()]
        if collisions and not replace:
            raise RuntimeError('Istniejące pliki; nic nie nadpisano. Sprawdź je i użyj --replace tylko świadomie:\n'+'\n'.join(map(str,collisions)))
        # Never replace symlinks or directories containing symlinks. No mutations before preflight.
        for _, dst, _ in operations:
            if dst.is_symlink() or (dst.is_dir() and any(p.is_symlink() for p in dst.rglob('*'))):
                raise RuntimeError(f'Cel zawiera symlink: {dst}. Uzgodnij ręcznie.')
        backups = []
        installed = []
        try:
            for src,dst,cfg in operations:
                dst.parent.mkdir(parents=True, exist_ok=True)
                if dst.exists():
                    # Backup is outside discovery paths (skills, instructions).
                    backup = cfg/'collaboration-backups'/stamp/str(len(backups))/dst.name
                    backup.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(dst), str(backup))
                    backups.append((dst,backup))
                if src is None:
                    continue  # Retired, owned skill is moved to backup only.
                installed.append(dst)
                if src.is_dir():
                    shutil.copytree(src,dst)
                else:
                    shutil.copy2(src,dst)
        except Exception:
            for dst in reversed(installed):
                if dst.is_dir(): shutil.rmtree(dst)
                elif dst.exists(): dst.unlink()
            for dst,backup in reversed(backups):
                shutil.move(str(backup),str(dst))
            raise
        for cfg in {cfg for _,_,cfg in copies}:
            receipt = cfg/'collaboration'/'install-receipt.json'
            if receipt.exists():
                old = cfg/'collaboration-backups'/stamp/'previous-receipt.json'
                old.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(receipt,old)
            receipt.write_text(json.dumps({'version':VERSION,'installed':[str(d) for _,d,c in copies if c==cfg], 'backups':[[str(d),str(b)] for d,b in backups if b.is_relative_to(cfg)]},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        print('Zainstalowano wybrane skille i instrukcje. Uruchom verify i zrestartuj klientów.')
        for dst,backup in backups: print(f'Kopia: {dst} -> {backup}')


def verify(hosts, opencode_v1=False, preserve_opencode_frontmatter=False):
    ok=True
    for host in hosts:
        cfg, instruction, skills = targets(host)
        expected = [(ROOT/'instructions'/'AGENTS.md', instruction)]
        expected += [(ROOT/'instructions'/name, cfg/'collaboration'/name) for name in MODULES]
        expected += [(ROOT/'templates'/name, cfg/'collaboration'/'templates'/name) for name in TEMPLATES]
        for source, path in expected:
            matches = path.is_file() and source.is_file() and path.read_bytes() == source.read_bytes()
            print(f'{host}: {"OK" if matches else "BRAK LUB RÓŻNICA"} {path}')
            ok &= matches
        for filename, text in agent_setup.global_agents(host, opencode_v1):
            path = cfg/'agents'/filename
            if host == 'opencode' and preserve_opencode_frontmatter and path.is_file() and not path.is_symlink():
                try:
                    _, body = split_frontmatter(path.read_bytes())
                    _, expected_body = split_frontmatter(text.encode('utf-8'))
                    matches = body.replace(b'\r\n', b'\n') == expected_body.replace(b'\r\n', b'\n')
                except RuntimeError:
                    matches = False
                print(f'{host}: {"OK (treść; frontmatter lokalny, niesprawdzony)" if matches else "BRAK LUB RÓŻNICA"} {path}')
            else:
                matches = path.is_file() and path.read_text(encoding='utf-8') == text
                print(f'{host}: {"OK" if matches else "BRAK LUB RÓŻNICA"} {path}')
            ok &= matches
        files = [cfg/'collaboration'/'revisions.json'] + [skills/name/'SKILL.md' for name in NAMES]
        for path in files:
            exists = path.is_file()
            print(f'{host}: {"OK" if exists else "BRAK"} {path}')
            ok &= exists
        for name in RETIRED:
            path = skills/name
            if path.exists() or path.is_symlink():
                print(f'{host}: WYCOFANY SKILL NADAL OBECNY {path}')
                ok = False
    return ok


def parse_args(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['prepare','install','verify'])
    p.add_argument('--host',choices=[*HOSTS,'both','all'],help='both = Codex + Claude (zgodność z v2.0)')
    for host in HOSTS:
        p.add_argument('--'+host, action='store_true', help=f'Wybierz {host}; flagi można łączyć')
    p.add_argument('--replace',action='store_true',help='Zastąp istniejące pliki po wykonaniu backupu')
    p.add_argument('--project', type=Path, help='Katalog główny projektu Git; tylko instalacja specjalisty')
    p.add_argument('--specialist', help='Nazwa specjalisty, np. psim-specialist')
    p.add_argument('--preserve-opencode-frontmatter', action='store_true', help='Zachowaj istniejący lokalny YAML agentów OpenCode; verify sprawdza tylko treść')
    p.add_argument('--opencode-v1', action='store_true', help='Starszy format uprawnień OpenCode V1')
    p.add_argument('--domain-profile', type=Path, help='Lokalny JSON z bazą wiedzy i jawnymi uprawnieniami MCP')
    p.add_argument('--update-specialist', action='store_true', help='Zastąp definicję projektową z lokalnym backupem; nie zmienia notatek')
    a=p.parse_args(argv)
    selected=[host for host in HOSTS if getattr(a,host)]
    if a.host and selected:
        p.error('Użyj --host albo osobnych flag, nie obu jednocześnie.')
    hosts=selected or (list(HOSTS) if a.host=='all' else [a.host] if a.host in HOSTS else ['codex','claude'])
    if (a.project is None) != (a.specialist is None):
        p.error('--project i --specialist wymagają siebie nawzajem.')
    if a.project is not None and (a.action=='prepare' or a.replace or not (selected or a.host)):
        p.error('Projekt wymaga jawnego hosta i install/verify; bez --replace.')
    if (a.domain_profile is not None or a.update_specialist) and a.project is None:
        p.error('Profil i aktualizacja specjalisty wymagają --project.')
    if a.update_specialist and a.action != 'install':
        p.error('--update-specialist jest dozwolone tylko dla install.')
    if a.preserve_opencode_frontmatter and ('opencode' not in hosts or a.project is not None or a.action=='prepare'):
        p.error('--preserve-opencode-frontmatter wymaga globalnego install/verify z OpenCode.')
    if a.opencode_v1 and 'opencode' not in hosts:
        p.error('--opencode-v1 wymaga wyboru OpenCode.')
    return a, hosts


def main():
    a,hosts=parse_args()
    if a.project is not None:
        profile = domain_profiles.load(a.domain_profile)
        if a.action=='install':
            agent_setup.install_project(a.project,hosts,a.specialist,a.opencode_v1,profile,a.update_specialist)
        elif not agent_setup.verify_project(a.project,hosts,a.specialist,a.opencode_v1,profile):
            return 1
    elif a.action=='prepare': prepare()
    elif a.action=='install': install(hosts,a.replace,a.opencode_v1,a.preserve_opencode_frontmatter)
    elif not verify(hosts,a.opencode_v1,a.preserve_opencode_frontmatter): return 1
    return 0

if __name__=='__main__':
    try: sys.exit(main())
    except (RuntimeError, OSError, subprocess.CalledProcessError, ValueError) as e:
        print(f'BŁĄD: {e}',file=sys.stderr); sys.exit(1)
