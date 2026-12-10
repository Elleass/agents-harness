# Profile agentów domenowych — v2.2.1

Profil jest lokalnym plikiem JSON, nie częścią publicznej konfiguracji. Instalator nie łączy się z MCP, nie dodaje serwera, nie zmienia opencode.json, nie zapisuje bazy współdzielonej i nie rozpoznaje automatycznie semantyki narzędzi. Bez profilu specjalista OpenCode otrzymuje deny-by-default, z odczytem kodu; wszystkie MCP, zapis plików i inne działania są niedozwolone.

## 1. Wiedza

Utwórz odrębny katalog, np. C:/workspace/resources/psim-knowledge, z index.md i notatkami:

```text
psim-knowledge/
├── index.md
├── architecture/
├── communication/
├── object-model/
├── internal-libraries/
├── integration-patterns/
├── database/
└── troubleshooting/
```

Indeks opisuje zakres, wersje, linki do notatek i źródła. Notatki powinny zawierać dowody, datę/rewizję, status weryfikacji i zakres obowiązywania. Nie kopiuj pełnych logów, sekretów, danych osobowych ani kodu bez zezwolenia firmy. Wiedzę wspólną trzymaj poza repozytoriami projektów; kontekst konkretnej integracji nadal w .knowledge/<specjalista>/ w jej projekcie. Instalator wymaga istniejącego index.md i nie tworzy ani nie nadpisuje wspólnej bazy.

## 2. Profil

Skopiuj [examples/domain-profile.json](../examples/domain-profile.json) do prywatnego katalogu (np. C:/workspace/resources/psim-knowledge/profile.json) i dostosuj ścieżkę. Sam przykład nie zezwala na żadne narzędzia MCP ani zapis.

| Pole | Znaczenie |
|---|---|
| shared_knowledge | Bezwzględna ścieżka do osobnego, istniejącego katalogu z index.md; opcjonalna |
| knowledge_write_files | Lista istniejących plików Markdown względem wspólnej bazy, do aktualizacji po zgodzie; domyślnie pusta |
| mcp.server | Rzeczywisty identyfikator serwera w konfiguracji OpenCode |
| mcp.read_tools | Pełne, dokładne nazwy akcji MCP; bez wildcardów |
| mcp.test_write_tools | Pełne nazwy wyłącznie bezpiecznych narzędzi zapisujących dane testowe; domyślnie pusta |
| mcp.test_only | Musi być true, aby lista zapisów była niepusta; deklaracja operatora, NIE weryfikacja środowiska |

W OpenCode nazwa akcji MCP ma postać <server>_<tool>. Skopiuj rzeczywiste nazwy po inspekcji implementacji i schematu narzędzi. Nie przyznawaj dostępu na podstawie samego prefiksu get/list/read. Nie dodawaj narzędzi wykonujących dowolne polecenia lub SQL. Nie wpisuj kluczy, tokenów, adresów produkcyjnych ani danych firmowych do profilu w publicznym repo. Wspólna baza działa także w Codex i Claude w trybie odczytu (zależnie od uprawnień hosta), ale profil uprawnień MCP i aktualizacji wiedzy jest w tej wersji obsługiwany tylko dla samego --opencode; inne kombinacje są odrzucane.

OpenCode: generator tworzy uporządkowane reguły V2 (lub legacy V1 z --opencode-v1). Odczyt i przeszukiwanie kodu są dozwolone, dostęp zewnętrzny ograniczony do wspólnej bazy przez reguły external_directory; tylko konkretne pliki wiedzy mają edit=ask, konkretne akcje MCP read=allow i test-write=ask. Nie dodajemy shell, subagent, execute ani szerokiego wildcard allow. Reguły klienta nie są sandboxem systemowym; inne agenty, dodatkowe konfiguracje, zapisane zgody i niestandardowe pluginy mogą mieć własne uprawnienia. Globalny routing zleca operacje domenowe specjaliście, ale nie blokuje natywnie MCP w primary agencie. Jeśli potrzebujesz wyłączności, skonfiguruj ją dodatkowo w polityce klienta i serwerze. Nie używaj stałej zgody na zapisy.

## 3. Instalacja / migracja

Po aktualizacji kodu harnessu z v2.2 zrestartuj klientów po instalacji globalnych instrukcji:

```powershell
py -3 setup.py install --opencode --replace
py -3 setup.py verify --opencode
```

Jeśli nie masz przygotowanego .sources, najpierw prepare i przegląd źródeł. Następnie z katalogu harnessu:

```powershell
$project = "C:/workspace/projects/psim"
$profile = "C:/workspace/resources/psim-knowledge/profile.json"
py -3 setup.py install --opencode --project $project --specialist psim-specialist --domain-profile $profile --update-specialist
py -3 setup.py verify --opencode --project $project --specialist psim-specialist --domain-profile $profile
```

Na nowej instalacji pomiń --update-specialist; przy migracji istniejącej definicji flaga jawnie pozwala ją zastąpić, zapisując kopię w .knowledge/<specjalista>/agent-backups/<timestamp>/ (lokalnie ignorowanej). Nie zastępuje notatek ani wspólnej bazy. Przejrzyj backup, aby przenieść potrzebne własne instrukcje świadomie. Zawsze podawaj ten sam profil i format V1/V2 przy verify. Zmiana profilu wymaga ponownego install --update-specialist. Wrapper PowerShell obsługuje -DomainProfile i -UpdateSpecialist. Aby wycofać wyjątki, zainstaluj specjalistę bez --domain-profile i z --update-specialist; zachowa notatki i przywróci domyślny brak MCP.

## 4. Warunki zapisu i test akceptacyjny

Najpierw uruchom odczyt na izolowanej instancji. Sprawdź, czy główny agent zleca specialistowi konkretne pytanie, odczyt index.md i narzędzie, a następnie otrzymuje wynik i dowody. Sprawdź także, że narzędzie spoza listy, shell, edycja kodu i zewnętrzna ścieżka nie są dostępne, a agent nie obchodzi odmowy. Sprawdź proponowanie aktualizacji wiedzy bez zapisu, dopiero potem jednorazową zgodę dla konkretnego wskazanego pliku.

Przed dopuszczeniem test-write zweryfikuj implementację MCP oraz izolację: serwer musi mieć wyłącznie testowe dane/połączenia, najmniejsze uprawnienia, blokować produkcję, rzeczywiste urządzenia i funkcje bezpieczeństwa oraz narzucać zakres operacji. Profil nie sprawdza tego technicznie. Nie testuj zapisu na żywym systemie; jeśli nie można zagwarantować izolacji, pozostaw listę zapisów pustą. Główny agent musi uzyskać osobną zgodę na konkretną operację i jej parametry; klient ma również zapytać. Testuj na niewpływającym na urządzenia testowym rekordzie, sprawdź stan przed i po oraz odmowę przy braku zgody. W razie niepewnego skutku bez automatycznych ponowień.

Dokumentacja: https://opencode.ai/docs/permissions/ i https://opencode.ai/docs/mcp-servers/ oraz https://opencode.ai/docs/migrate-v1/. Testy offline: py -3 -m unittest -v test_setup test_agent_setup test_domain_profiles. Nie są testami realnych klientów ani MCP.

## 5. Odczyt referencji (v2.2.2)
Profil domenowy obsługuje read_paths (istniejące bezwzględne katalogi) i external_read (ask, domyślnie, lub deny). Współdzielona baza nadal jest osobnym dozwolonym katalogiem. Reguły zewnętrznego odczytu nie przyznają edycji ani MCP. Szczegóły, ograniczenia i instalacja: [read-access.md](read-access.md). Powyższy opis domyślnego deny-by-default pozostaje dla pozostałych operacji; dostęp do zewnętrznych katalogów od v2.2.2 jest jawnie ask, chyba że profil wybierze deny.
