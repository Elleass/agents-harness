"""Local, opt-in domain profiles. No MCP connection or client config mutation."""
import json
from pathlib import Path
import re

import read_access


def load(path=None):
    if path is None:
        return {}
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f'Powtórzony klucz profilu: {key}')
            result[key] = value
        return result
    data = json.loads(Path(path).read_text(encoding='utf-8-sig'), object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError('Profil musi być obiektem JSON.')
    return data


def safe_path(path):
    path = Path(path).expanduser().resolve(strict=True)
    if any(c in path.as_posix() for c in '*?[]{}\n\r'):
        raise ValueError('Ścieżka nie może zawierać metaznaków reguł uprawnień.')
    return path


def normalize(data, root, hosts):
    if set(data)-{'shared_knowledge', 'knowledge_write_files', 'mcp', 'read_paths', 'external_read'}:
        raise ValueError('Nieznane pola profilu domenowego.')
    access = read_access.normalize({key: data[key] for key in ('read_paths','external_read') if key in data})
    shared = None
    if 'shared_knowledge' in data:
        value = data['shared_knowledge']
        if not isinstance(value, str) or not Path(value).expanduser().is_absolute():
            raise ValueError('shared_knowledge wymaga istniejącej ścieżki bezwzględnej.')
        shared = safe_path(value)
        index = shared/'index.md'
        if not shared.is_dir() or not index.is_file() or index.is_symlink():
            raise ValueError('Współdzielona baza musi zawierać zwykły plik index.md.')
        if shared == root or shared.is_relative_to(root) or root.is_relative_to(shared):
            raise ValueError('Współdzielona baza musi być odrębnym katalogiem poza projektem.')
    files = data.get('knowledge_write_files', [])
    if not isinstance(files, list) or not all(isinstance(x, str) for x in files):
        raise ValueError('knowledge_write_files musi być listą ścieżek względnych.')
    notes = []
    for value in files:
        rel = Path(value)
        if not shared or rel.is_absolute() or rel.drive or '..' in rel.parts or rel.suffix.lower() != '.md' or rel.name.lower() in {'agents.md','claude.md','skill.md'} or any(part.startswith('.') for part in rel.parts):
            raise ValueError(f'Niedozwolony plik wiedzy: {value}')
        path = safe_path(shared/rel)
        if not path.is_file() or not path.is_relative_to(shared) or path != shared/rel:
            raise ValueError(f'Plik wiedzy musi istnieć wewnątrz bazy bez dowiązań: {value}')
        notes.append(path.as_posix())
    mcp = data.get('mcp', {})
    if not isinstance(mcp, dict) or set(mcp)-{'server','read_tools','test_write_tools','test_only'}:
        raise ValueError('Nieprawidłowa sekcja mcp.')
    server = mcp.get('server', '')
    if not isinstance(server, str) or (server and (not re.fullmatch(r'[a-z][a-z0-9-]*',server) or server in {'opencode','external','worktree'})):
        raise ValueError('Podaj rzeczywisty identyfikator serwera MCP (np. psim).')
    reads, writes = [], []
    for key, target in [('read_tools',reads),('test_write_tools',writes)]:
        items = mcp.get(key, [])
        if not isinstance(items,list):
            raise ValueError(f'{key} musi być listą pełnych nazw narzędzi.')
        for action in items:
            if not server or not isinstance(action,str) or not re.fullmatch(re.escape(server)+r'_[A-Za-z0-9][A-Za-z0-9_-]*',action):
                raise ValueError(f'Nieprawidłowa pełna nazwa narzędzia MCP: {action}')
            target.append(action)
    if len(set(reads+writes)) != len(reads+writes):
        raise ValueError('Narzędzie MCP może wystąpić tylko raz, w jednej kategorii.')
    if not isinstance(mcp.get('test_only',False),bool) or (writes and mcp.get('test_only') is not True):
        raise ValueError('Zapis MCP wymaga jawnego test_only: true i izolowanego serwera testowego.')
    if (reads or writes or notes) and list(hosts)!=['opencode']:
        raise ValueError('Uprawnienia MCP i zapis wiedzy są obsługiwane wyłącznie dla --opencode.')
    return {'shared':shared.as_posix() if shared else None,'notes':sorted(set(notes)), 'reads':sorted(reads),'writes':sorted(writes), 'read_access':access}


def rules(profile, legacy=False):
    # Start deny-by-default; allow only the named capabilities. No generic shell,
    # edit, delegation, other MCP, web, execute or plugin actions.
    out = [('*','*','deny'), ('read','*','allow'), ('grep','*','allow'), ('glob','*','allow')]
    shared = profile['shared']
    out += read_access.external_rules(profile['read_access'], [shared] if shared else [])
    out += read_access.secret_rules()
    out += [('edit',path,'ask') for path in profile['notes']]
    out += [(action,'*','allow') for action in profile['reads']]
    out += [(action,'*','ask') for action in profile['writes']]
    return format_rules(out, legacy)


def format_rules(out, legacy=False):
    if not legacy:
        lines = ['permissions:']
        for action, resource, effect in out:
            lines += ['  - action: '+json.dumps(action,ensure_ascii=False), '    resource: '+json.dumps(resource,ensure_ascii=False), '    effect: '+effect]
        return lines
    grouped = {}
    for action, resource, effect in out:
        grouped.setdefault(action,{})[resource] = effect
    lines = ['permission:']
    for action, resources in grouped.items():
        key = '  '+json.dumps(action,ensure_ascii=False)+':'
        if list(resources)==['*']:
            lines.append(key+' '+resources['*'])
        else:
            lines.append(key)
            for resource,effect in resources.items():
                lines.append('    '+json.dumps(resource,ensure_ascii=False)+': '+effect)
    return lines


def guidance(profile):
    lines = ['## Profil domenowy (lokalny, jawny)', 'Wiedza projektowa i współdzielona nie zastępują bieżącej wersji kodu ani danych MCP. Odczytuj tylko potrzebne materiały.']
    if profile['shared']:
        lines.append('Współdzielona baza: '+profile['shared']+'/index.md. Odczytaj indeks na żądanie; korzystaj z innych projektów tylko jako potrzebnych referencji w granicach polityki odczytu.')
    lines += ['MCP read-only (wyłącznie jawna lista): '+(', '.join(profile['reads']) or 'brak')+'.',
              'MCP test-write (wymaga zgody): '+(', '.join(profile['writes']) or 'brak')+'.',
              'Dozwolone pliki wiedzy do aktualizacji po zgodzie: '+(', '.join(profile['notes']) or 'brak')+'.',
              'Przed odczytem MCP potwierdź zakres delegacji i docelową instancję. Zapis wyłącznie na izolowanej instancji testowej z serwerowym ograniczeniem uprawnień. Główny agent musi przekazać osobną zgodę człowieka na konkretne narzędzie, cel, parametry i oczekiwany efekt; potwierdź je też w hoście (tylko jednorazowa zgoda). Nie używaj zapisu przy nieznanym środowisku, nie wykonuj operacji na produkcji ani sterowania rzeczywistymi urządzeniami, alarmami, kontrolą dostępu, uprawnieniami lub funkcjami bezpieczeństwa. Nie używaj narzędzi dowolnego SQL/poleceń ani nie obchodź ograniczeń. Odczytaj stan przed i po, zgłoś wynik i nie ponawiaj automatycznie przy niepewnym skutku.',
              'Zmianę wiedzy najpierw zaproponuj z dowodem, wersją i treścią diffu. Aktualizuj tylko jawnie wskazany plik po zgodzie człowieka i hosta; pozostałe zmiany przekazuj jako propozycje. Nie zapisuj sekretów. Gdy narzędzie, źródło lub zgoda są niedostępne, zwróć blokadę, nie obchodź jej.']
    return '\n'.join(lines)+'\n'+read_access.guidance(profile['read_access'])
