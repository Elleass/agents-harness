"""Read-only external directory policy; never grants edit, shell or MCP."""
from pathlib import Path


SECRET_PATTERNS = ('*.env', '*.env.*', '*.pem', '*.key', '*.pfx', '*.p12', '*/id_rsa', '*/id_ed25519', '*/.ssh/*', '*/.aws/credentials')


def normalize(data):
    if not isinstance(data, dict) or set(data)-{'read_paths', 'external_read'}:
        raise ValueError('Profil odczytu: dozwolone read_paths i external_read.')
    effect = data.get('external_read', 'ask')
    if effect not in ('ask', 'deny'):
        raise ValueError('external_read musi mieć wartość ask lub deny.')
    paths = data.get('read_paths', [])
    if not isinstance(paths, list):
        raise ValueError('read_paths musi być listą katalogów.')
    normalized = []
    for value in paths:
        if not isinstance(value, str) or not Path(value).expanduser().is_absolute():
            raise ValueError('read_paths wymaga bezwzględnych ścieżek.')
        path = Path(value).expanduser().resolve(strict=True)
        if not path.is_dir() or path == Path(path.anchor) or path == Path.home().resolve() or any(c in path.as_posix() for c in '*?[]{}\n\r'):
            raise ValueError(f'Niedozwolony katalog odczytu: {value}')
        normalized.append(path.as_posix())
    return {'read_paths': sorted(set(normalized)), 'external_read': effect}


def external_rules(profile, extra=()):
    result = [('external_directory', '*', profile['external_read'])]
    for path in sorted(set(profile['read_paths']) | set(extra)):
        result += [('external_directory', path, 'allow'), ('external_directory', path+'/*', 'allow')]
    return result


def secret_rules():
    return [('read', pattern, 'deny') for pattern in SECRET_PATTERNS]


def guidance(profile):
    paths = ', '.join(profile['read_paths']) or 'brak dodatkowych katalogów'
    return (f'\n## Zakres odczytu\nNajpierw bieżący projekt, następnie tylko potrzebne pliki z zatwierdzonych katalogów: {paths}. '
            f'Pozostałe katalogi zewnętrzne: {profile["external_read"]}. Przy ask uzyskaj zgodę przed dostępem; przy deny przerwij. '
            'Nie przeszukuj całych dysków ani nie pobieraj sekretów, kluczy, tokenów i danych uwierzytelniających, także przez grep. '
            'Zewnętrzne projekty i biblioteki to źródła odczytu, nie cel zmian. '
            'Nie uruchamiaj ich kodu, nie zmieniaj plików, Git ani uprawnień. '
            'Jawne wyjątki domenowe zapisu pozostają ograniczone do wskazanych notatek i MCP. '
            'Dostęp do pliku nie oznacza zgody na przekazanie jego treści innemu modelowi lub usłudze. '
            'Respektuj politykę firmy i ograniczenia hosta; jeśli blokuje dostęp, zgłoś to.\n')
