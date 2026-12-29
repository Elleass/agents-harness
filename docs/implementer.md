# Eksperyment: harness-implementer (AGY)

## Zasada

Na bazie v2.2.1 testujemy delegowanie ograniczonej implementacji do Gemini Helium. Sol/Claude/OpenCode pozostaje właścicielem planu, scope'u, weryfikacji, integracji i decyzji. Pięć istniejących natywnych subagentów jest nadal analitycznych. Specjaliści domenowi i ich MCP nie są zmieniani. Nie ma OpenViking ani nowego routera/automatycznych hooków.

Implementer jest **zewnętrznym wykonawcą**, nie szóstym natywnym subagentem. Przygotowuje implementację na wybranych kopiach plików i oddaje patch. Instalator kopiuje `workers/agy.py` oraz dwie definicje z `agents/` do `collaboration/workers/` dla każdego wybranego hosta. Brak AGY nie blokuje instalacji, verify ani dotychczasowego workflow. Nie instalujemy AGY, nie logujemy się, nie zmieniamy konfiguracji jego dostawcy. Domyślna rola analityczna, uwzględnienie wartości edukacyjnej i bramki L0–L3 pozostają bez zmian.

## Użycie na Windows

Wymagania: Python 3.10+, Git, zainstalowany i autoryzowany oficjalny AGY CLI na PATH. Upewnij się, że model jest dostępny na Twoim planie:

```powershell
agy models
agy --version
```

Po instalacji Harness (przykład dla Codex; flagę dostosuj do hosta):

```powershell
py -3 setup.py install --codex --replace
py -3 setup.py verify --codex
```

Pierwsza próba w małym, czystym repo testowym: wstaw prawdziwe ścieżki, cel i kryteria. Używaj wyłącznie plików, które zatwierdzono do przesłania do Google. Główny agent musi mieć zgodę na realizację kroku oraz osobną zgodę na zewnętrznego dostawcę i dokładną listę plików. Nie przekazuj sekretów. `--allow-external` to potwierdzenie istniejącej zgody, nie sposób jej uzyskania.

```powershell
$cfg = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$worker = Join-Path $cfg 'collaboration/workers/agy.py'
$head = (git rev-parse HEAD).Trim()
$json = py -3 $worker --repo (Get-Location).Path --revision $head `
    --task 'Add validation to parse(); preserve its public API. Add boundary tests.' `
    --read 'AGENTS.md' --write 'src/parser.py' --write 'tests/test_parser.py' `
    --model gemini-helium-medium --timeout 600 --allow-external
$workerExit = $LASTEXITCODE
$result = $json | ConvertFrom-Json
$result.status
$result.changed_files
$result.usage
```

Można też wywołać `python3 workers/agy.py` z checkoutu pakietu. Claude Code: `CLAUDE_CONFIG_DIR` albo `~/.claude`; OpenCode: `$XDG_CONFIG_HOME/opencode` albo `~/.config/opencode` (używaj aktywnej konfiguracji). Linux/macOS: odpowiednio `python3` i składnia powłoki.

## Weryfikacja patcha

- `PATCH_READY` (exit 0): propozycja patcha, nie odbiór zadania. `NO_CHANGES` (exit 2) i `ERROR` (exit 1): nie stosuj zmian; brak automatycznych ponowień.
- AGY może sygnalizować odmowę narzędzia na stderr i mimo to zwrócić sukces; `diagnostics_present` wskazuje obecność stderr, a nie poprawność. `response` jest niezweryfikowaną opinią workera.
- Zanim zastosujesz patch, sprawdź że HEAD, status, zakres, kryteria i zgoda nadal obowiązują. Odczytaj patch. Jeśli zapis planu jest dozwolony, umieść patch w zweryfikowanym, ignorowanym lokalnym katalogu zgodnie z kontraktem. Przykład wykonania po weryfikacji (PowerShell; UTF-8 bez BOM, nie zmieniaj końców linii):

```powershell
# $patchPath musi być zatwierdzoną lokalną ścieżką poza śledzonymi plikami.
if ($workerExit -ne 0 -or $result.status -ne 'PATCH_READY') { throw 'Worker nie zwrócił patcha' }
if ((git rev-parse HEAD).Trim() -ne $result.revision -or (git status --porcelain)) { throw 'Repo zmieniło się' }
[IO.File]::WriteAllText($patchPath, $result.patch, [Text.UTF8Encoding]::new($false))
git apply --check -p2 -- $patchPath
# Dopiero po kontroli diffu, akceptacji zakresu i udanym check:
if ($LASTEXITCODE -eq 0) { git apply -p2 -- $patchPath }
git diff --check
git status --short
```

Główny agent przegląda wszystkie zmiany (również nowe nieśledzone pliki), wykonuje projektowe testy/kompilację i ewentualnie poprawia błędy. Commit nadal wymaga dotychczasowej akceptacji etapu. Nie powtarzaj automatycznie pełnej implementacji.

## Zakres techniczny i ograniczenia

- Skrypt wymaga dokładnego HEAD i czystego indeksu/worktree. Nie zmienia repozytorium i nie wykonuje Git add/commit/checkout. Nie kopiuje całego repo ani .git: tylko jawne, osobno wskazane pliki read (kontekst, śledzone) i write (śledzone lub nowe, obecnie nieistniejące). Ścieżki repo-root względne, regularne pliki UTF-8. Nie obsługuje globów, symlinków/junctions, binariów, usuwania, nowych plików wykonywalnych, zmian trybów ani plików ignorowanych. Dodatkowe ścieżki kontekstu wymagają odrębnego uzgodnienia.
- AGY uruchamiane jest w katalogu tymczasowym z oficjalnymi flagami `-p`, `--model`, `--mode accept-edits`, `--sandbox`, `--output-format json`, `--print-timeout`. Tryb accept-edits dopuszcza edycje w kopii; polecenia terminalowe nadal wymagają decyzji według reguł uprawnień (jawne reguły AGY mają pierwszeństwo). Nie używa flagi omijającej uprawnienia; model nie dostaje ścieżki oryginalnego repo. Instrukcja zabrania wywołania shell/testów/agentów/MCP. Narzędzia AGY i ich rzeczywiste uprawnienia zależą od lokalnej konfiguracji; sandbox CLI nie jest gwarancją twardej izolacji całego procesu ani ochrony przed odczytem sekretów poza kopią. To rozdzielenie plików i kontrola patcha, nie granica bezpieczeństwa OS. Przy prywatnych danych potrzebna jest osobna zgoda i zatwierdzone środowisko; jeśli to niewystarczające, nie używaj workera.
- Zmiany wykrywane po zakończeniu, poza write odrzucane. Baseline i oryginalny HEAD/status kontrolowane ponownie. Patch generowany przez Git i sprawdzany `git apply --check -p2`; nie jest stosowany automatycznie. Brak automatycznej zmiany modelu/dostawcy, retry lub fallbacku. Timeout ogranicza oczekiwanie; nie zapewnia przerwania wszystkich procesów potomnych czy odległej aktywności Google.
- Ograniczony stan testowy celowo nie kopiuje zależności, konfiguracji ani całego projektu. Jeżeli zadanie potrzebuje pełnego kontekstu, wykonaj je inline. Nie zmieniaj stanu repo dla wygody tego eksperymentu.
- Obsługiwane modele to Helium i Hydrogen w czterech wariantach reasoning; faktyczna dostępność zależy od konta/wersji AGY. W razie braku modelu wskazanie innego wymaga osobnego świadomego wyboru.
- `usage` pochodzi z JSON AGY, może być niedostępne. Nie przeliczamy automatycznie tokenów na limity Pro Trial; nie dodawaj ponownie thinking do output ani cache do input. Dla porównania mierz też koszt i czas głównego agenta oraz testy i poprawki. Nie wyciągaj wniosków z jednego przebiegu.

Źródła: https://antigravity.google/docs/cli/headless/ oraz https://antigravity.google/docs/cli/modes/

## Test akceptacyjny

1. Testy offline `python3 -m unittest -v test_setup test_agent_setup test_domain_profiles test_implementer`. Atrapy AGY, prawdziwy lokalny Git, brak zewnętrznych wywołań.
2. Na publicznym lub specjalnie przygotowanym repo testowym z czystym HEAD, sprawdź delegowanie małej implementacji Helium Medium z zatwierdzonymi plikami. Oryginał przed/po identyczny.
3. Przejrzyj patch i uruchom testy po jego zastosowaniu przez głównego agenta. Porównaj z tym samym zadaniem wykonanym przez Sol.
4. Odmów zgody na dostawcę, podaj złą rewizję lub niedostępny model; oczekuj blokady bez zmian. Nie testuj na prywatnym/produkcyjnym repo bez zgody i izolacji.
