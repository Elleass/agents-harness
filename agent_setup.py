"""Render functional and project-scoped agents without changing client settings."""
import json
from pathlib import Path
import re
import subprocess
import datetime as dt

import domain_profiles
import read_access

ROOT = Path(__file__).resolve().parent
ROLES = ('codebase-explorer', 'researcher', 'architect', 'debugger', 'reviewer')
HOST_DIRS = {'codex': '.codex', 'claude': '.claude', 'opencode': '.opencode'}


def render(host, name, description, body, opencode_v1=False, read_profile=None):
    contract = (ROOT/'agents'/'contract.md').read_text(encoding='utf-8')
    prompt = contract.rstrip()+'\n\n'+body.strip()+'\n'
    if read_profile is not None:
        prompt += read_access.guidance(read_profile)
    if host == 'codex':
        # JSON string quoting is valid TOML basic-string quoting for these texts.
        return name+'.toml', '\n'.join(f'{key} = {json.dumps(value, ensure_ascii=False)}' for key,value in [('name',name),('description',description),('developer_instructions',prompt)])+'\n'
    lines = ['---', 'description: '+json.dumps(description, ensure_ascii=False)]
    research = name == 'harness-researcher'
    if host == 'claude':
        lines += ['name: '+name, 'tools: Read, Grep, Glob'+(', WebSearch, WebFetch' if research else ''), 'model: inherit']
    elif host == 'opencode':
        lines += ['mode: subagent']

        out = [('*','*','deny'), ('read','*','allow'), ('grep','*','allow'), ('glob','*','allow'), ('skill','*','allow')]
        if research:
            out += [('webfetch','*','allow'), ('websearch','*','allow')]
        out += read_access.external_rules(read_profile or read_access.normalize({}))
        out += read_access.secret_rules()
        # Explicit denials make write/delegation constraints visible in both formats.
        out += [(action,'*','deny') for action in ('edit', 'bash' if opencode_v1 else 'shell', 'task' if opencode_v1 else 'subagent', 'execute')]
        lines += domain_profiles.format_rules(out, opencode_v1)
    else:
        raise ValueError(f'Nieznany host: {host}')
    return name+'.md', '\n'.join(lines+['---', '', prompt])


def global_agents(host, opencode_v1=False, read_profile=None):
    read_profile = read_profile or read_access.normalize({})
    for role in ROLES:
        description, body = (ROOT/'agents'/(role+'.md')).read_text(encoding='utf-8').split('\n',1)
        yield render(host, 'harness-'+role, description, body, opencode_v1, read_profile)


def project_files(hosts, name, opencode_v1=False, profile=None):
    if not re.fullmatch(r'[a-z][a-z0-9]*(?:-[a-z0-9]+)*-specialist',name) or len(name)>64 or name.startswith('harness-'):
        raise ValueError('Nazwa specjalisty: np. psim-specialist (małe litery ASCII, maks. 64 znaki).')
    knowledge = Path('.knowledge')/name
    body = (ROOT/'agents'/'domain-specialist.md').read_text(encoding='utf-8').replace('@NAME@',name).replace('@INDEX@',(knowledge/'index.md').as_posix())
    native = {}
    for host in hosts:
        filename, text = render(host,name,f'Specjalista domenowy projektu: {name}. Użyj, gdy potrzeba wiedzy specyficznej dla systemu.',body,opencode_v1)
        if profile is not None:
            prompt = (ROOT/'agents'/'domain-contract.md').read_text(encoding='utf-8')+'\n'+body.replace('nigdy nie modyfikuj notatek samodzielnie.', 'aktualizuj notatki tylko w granicach jawnego profilu i po zgodzie.')+'\n'+domain_profiles.guidance(profile)
            if host == 'opencode':
                description = f'Specjalista domenowy projektu: {name}. Wiedza systemu i jawnie delegowane operacje MCP.'
                text = '\n'.join(['---','description: '+json.dumps(description,ensure_ascii=False),'mode: subagent',*domain_profiles.rules(profile,opencode_v1),'---','',prompt])
            else:
                filename, text = render(host,name,f'Specjalista domenowy projektu: {name}. Użyj, gdy potrzeba wiedzy specyficznej dla systemu.',body+'\n'+domain_profiles.guidance(profile),opencode_v1)
        native[Path(HOST_DIRS[host])/'agents'/filename] = text
    notes = {
        knowledge/'index.md': f'# {name}\n\nUzupełnij zakres systemu, wersję i mapę wiarygodnych źródeł.\n\n- [Architektura](architecture.md)\n- [Wzorce integracji i kontrakty](patterns.md)\n- [Znane problemy](known-issues.md)\n\nNie zapisuj sekretów. Oznacz źródło, rewizję i status weryfikacji każdej informacji.\n',
        knowledge/'architecture.md': '# Architektura\n\nKomponenty, odpowiedzialności, przepływy, cykl życia, źródła i rewizje.\n',
        knowledge/'patterns.md': '# Wzorce i kontrakty\n\nZweryfikowane praktyki, ograniczenia i przykłady ze źródłami.\n',
        knowledge/'known-issues.md': '# Znane problemy\n\nObjaw, warunki, przyczyna lub hipoteza, dowód, obejście i wersja.\n',
    }
    return native, notes, knowledge


def git(root, *args, check=True):
    return subprocess.run(['git','-C',str(root),*args],check=check,capture_output=True,text=True,encoding='utf-8')


def ignored(root, path):
    result = git(root,'check-ignore','-q','--',path.as_posix(),check=False)
    if result.returncode not in (0,1):
        raise RuntimeError(result.stderr.strip() or 'git check-ignore nie powiódł się')
    return result.returncode == 0


def project_preflight(project, hosts, name, opencode_v1=False, profile=None):
    root = Path(project).expanduser().resolve(strict=True)
    if not root.is_dir() or Path(git(root,'rev-parse','--show-toplevel').stdout.strip()).resolve()!=root:
        raise RuntimeError('Podaj katalog główny repozytorium Git.')
    normalized = domain_profiles.normalize(profile or {}, root, hosts)
    native, notes, knowledge = project_files(hosts,name,opencode_v1,normalized)
    for rel in [*native, *notes]:
        path = root/rel
        for part in (path,*path.parents):
            if part == root:
                break
            if part.is_symlink() or getattr(part,'is_junction',lambda:False)():
                raise RuntimeError(f'Symlink/junction wymaga ręcznego uzgodnienia: {part}')
        if path.resolve()!=path or (path.exists() and not path.is_file()):
            raise RuntimeError(f'Nieprawidłowy cel: {path}')
    for rel in [*native, knowledge]:
        if git(root,'ls-files','-z','--',rel.as_posix()).stdout:
            raise RuntimeError(f'Ścieżka śledzona w Git: {rel}')
    return root,native,notes,knowledge


def install_project(project, hosts, name, opencode_v1=False, profile=None, update=False):
    root,native,notes,knowledge = project_preflight(project,hosts,name,opencode_v1,profile)
    replacements = {}
    backups = {}
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    for rel,text in native.items():
        path = root/rel
        if path.exists() and path.read_text(encoding='utf-8')!=text:
            if not update:
                raise RuntimeError(f'Istniejąca definicja różni się; użyj --update-specialist po przeglądzie: {path}')
            backup = knowledge/'agent-backups'/stamp/(rel.parts[0]+'-'+path.name+'.bak')
            for part in (root/backup, *(root/backup).parents):
                if part == root:
                    break
                if part.is_symlink() or getattr(part,'is_junction',lambda:False)():
                    raise RuntimeError(f'Symlink/junction w ścieżce backupu: {part}')
            if (root/backup).exists():
                raise RuntimeError(f'Backup już istnieje: {backup}')
            replacements[rel] = path.read_bytes()
            backups[backup] = replacements[rel]
    paths = [*native,*notes,*backups]
    exclude = Path(git(root,'rev-parse','--path-format=absolute','--git-path','info/exclude').stdout.strip())
    if exclude.is_symlink() or exclude.parent.is_symlink():
        raise RuntimeError(f'Niebezpieczna ścieżka exclude: {exclude}')
    patterns = ['/'+p.as_posix() for p in native if not ignored(root,p)]
    if any(not ignored(root,p) for p in [*notes,*backups]):
        patterns += ['/'+knowledge.as_posix()+'/']
    old = exclude.read_bytes() if exclude.exists() else None
    added = ('\n# agents-harness: lokalny specjalista\n'+'\n'.join(patterns)+'\n').encode('utf-8') if patterns else b''
    created = []
    replaced = []
    try:
        if added:
            exclude.parent.mkdir(parents=True,exist_ok=True)
            with exclude.open('ab') as stream:
                stream.write(added)
        if not all(ignored(root,p) for p in paths):
            raise RuntimeError('Git nie ignoruje wszystkich plików; sprawdź reguły .gitignore.')
        for rel,data in backups.items():
            path = root/rel
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as stream:
                created.append(path)
                stream.write(data)
        for rel,text in {**native,**notes}.items():
            path = root/rel
            if rel in replacements:
                if path.read_bytes()!=replacements[rel]:
                    raise RuntimeError(f'Definicja zmieniła się podczas instalacji: {path}')
                replaced.append(rel)
                path.write_text(text,encoding='utf-8',newline='\n')
                continue
            if path.exists():
                continue
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('x',encoding='utf-8',newline='\n') as stream:
                created.append(path)
                stream.write(text)
    except Exception:
        for rel in reversed(replaced):
            (root/rel).write_bytes(replacements[rel])
        for path in reversed(created):
            path.unlink()
        if added and exclude.is_file() and exclude.read_bytes()==(old or b'')+added:
            if old is None:
                exclude.unlink()
            else:
                exclude.write_bytes(old)
        raise
    for backup in backups:
        print(f'Kopia poprzedniej definicji: {root/backup}')
    print(f'Lokalny specjalista {name}: {root} ({", ".join(hosts)}). Uzupełnij {knowledge}/index.md.')


def verify_project(project, hosts, name, opencode_v1=False, profile=None):
    root,native,notes,_ = project_preflight(project,hosts,name,opencode_v1,profile)
    ok = True
    for rel,text in {**native,**notes}.items():
        path = root/rel
        valid = path.is_file() and ignored(root,rel) and (rel in notes or path.read_text(encoding='utf-8')==text)
        print(f'{"OK" if valid else "BRAK LUB RÓŻNICA"} {rel}')
        ok &= valid
    return ok
