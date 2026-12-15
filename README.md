# Agent Workflow Kit 2.3 — Codex + Claude Code + OpenCode

Cel: adaptacyjna współpraca programisty z agentem; rozwój, zrozumienie, samodzielność i produktywność. Nie instalujemy pełnych frameworków ani własnych skilli. V2.2 dodaje pięciu własnych subagentów analitycznych i lokalnych specjalistów projektowych. Pakiet zawiera krótki globalny kontrakt, moduły ładowane na żądanie, routing, szablony, instalator i selektywny manifest publicznych źródeł. Nie zawiera kodu upstream — pobierany jest w kroku prepare, następnie możesz go przejrzeć. Instalator kopiuje całe katalogi wybranych skilli z referencjami i skryptami; nie uruchamia ich. Dwanaście katalogów skilli, w tym trzy z ECC; ce-work wycofano.

## 1. Wymagania i instalacja (Windows, PowerShell)

Potrzebujesz Git, Python 3.10+ i zainstalowanych klientów (Codex / Claude Code / OpenCode). Rozpakuj ZIP do osobnego katalogu, otwórz PowerShell w nim. Zamknij aktywne sesje. Przed instalacją sprawdź firmową politykę użycia agentów i skilli.

```powershell
py -3 setup.py prepare
```

Powyższe pobiera pięć publicznych repozytoriów do `.sources/` i zapisuje ich SHA w `.sources/revisions.json`. Nie modyfikuje konfiguracji klientów. Przejrzyj wybrane SKILL.md i skrypty, zwłaszcza planowanie i CE. Następnie:

```powershell
py -3 setup.py install --host both
py -3 setup.py verify --host both
```

Jeśli istnieje globalna instrukcja lub któryś katalog skilla, instalator zakończy pracę **bez nadpisania**. Porównaj pliki z `instructions/AGENTS.md`; usuń lub przenieś sprzeczne globalne reguły ręcznie, albo świadomie zastąp istniejące pliki z backupem:

```powershell
py -3 setup.py install --host both --replace
```

Wybieraj osobne flagi: `--codex`, `--claude`, `--opencode` (można łączyć), albo `--host codex|claude|opencode|both|all`. Bez flag oraz `--host both` zachowują domyślną parę Codex + Claude; `--host all` wybiera wszystkich trzech. Nie łącz `--host` z osobnymi flagami.

Tylko OpenCode:

```powershell
py -3 setup.py prepare
py -3 setup.py install --opencode
py -3 setup.py verify --opencode
```

Przy aktualizacji użyj `--replace`. Możesz też wywołać `./setup.ps1 -Action install -OpenCode` lub połączyć `-Codex -OpenCode`. Na Linux/macOS użyj `python3` zamiast `py -3`. Alternatywnie Windows: `./setup.ps1 -Action prepare`, `./setup.ps1 -Action install -HostTarget both`, `./setup.ps1 -Action verify`. Jeżeli polityka uruchamiania PowerShell blokuje skrypt, użyj bezpośrednio Pythona, nie zmieniaj polityki systemowej.

Po instalacji wykonaj instrukcję `context7.md` osobno (MCP). Nie dodajemy żadnych hooków, kluczy ani ustawień uprawnień. Zrestartuj klientów.

## 2. Gdzie trafiają pliki

| Zawartość | Codex | Claude Code | OpenCode |
|---|---|---|---|
| Identyczny kontrakt | `~/.codex/AGENTS.md` | `~/.claude/CLAUDE.md` | `~/.config/opencode/AGENTS.md` |
| Moduły, routing i szablony | `~/.codex/collaboration/` | `~/.claude/collaboration/` | `~/.config/opencode/collaboration/` |
| Skille | `~/.agents/skills/` | `~/.claude/skills/` | `~/.config/opencode/skills/` |
| Backup | `~/.codex/collaboration-backups/` | `~/.claude/collaboration-backups/` | `~/.config/opencode/collaboration-backups/` |

OpenCode uwzględnia `XDG_CONFIG_HOME` (domyślnie `~/.config`). Nie zmieniamy opencode.json ani dodatkowego `OPENCODE_CONFIG_DIR`. Sam OpenCode wykrywa też kompatybilne skille z `.claude/skills` i `.agents/skills`; wybór flagi ogranicza zapisy instalatora, a nie mechanizm discovery klienta. Sprawdź duplikaty oraz wycofany ce-work w pozostałych katalogach. [Instrukcje OpenCode](https://opencode.ai/docs/instructions), [skille](https://opencode.ai/docs/skills).

Uwzględniamy CODEX_HOME i CLAUDE_CONFIG_DIR (ścieżka skilli Codex jest użytkownika, niezależna od CODEX_HOME). W instalacji WSL wykonaj kroki w tym samym systemie, w którym działa agent. Globalne instrukcje są kopiami tego samego źródła; edytuj pliki w `instructions/` oraz `templates/` i synchronizuj wybrane instalacje po przeglądzie. Nie są automatycznie synchronizowane. Istniejący `AGENTS.override.md` blokuje instalację Codex. Nie modyfikujemy repozytoriów projektów. W Claude sprawdź `/config` → Project instructions, jeżeli projekt ma jednocześnie CLAUDE.md i AGENTS.md; w starszych wersjach projektowy CLAUDE.md może importować `@AGENTS.md`.

WAŻNE: jeżeli stary prompt pozostaje także w ustawieniach aplikacji Codex/Claude, wyłącz go po ręcznej weryfikacji. Nie zostawiaj sprzecznego automatycznego commit/push. Zainstalowane wcześniej pełne pluginy CE/PWF lub kopie skilli mogą dublować nowe skille i nadal uruchamiać hooki; sprawdź listę pluginów i ręcznie wyłącz duplikaty. Instalator ich nie usuwa. Host może też mieć reguły organizacyjne i hooki niezależne od pakietu.

## Zmiany w v2.3 — opcjonalny OpenViking MCP

Harness korzysta z istniejącego, zatwierdzonego serwera OpenViking wyłącznie przez MCP na żądanie. Nie instaluje serwera, pluginów ani hooków, nie konfiguruje automatycznego capture/recall i nie modyfikuje konfiguracji klientów. Context7, workflow L0–L3, skille, `.planning/`, `.knowledge/` i uprawnienia specjalistów pozostają bez zmian. OpenViking nie jest wymagany do działania kitu.

- Skonfiguruj MCP według dokumentacji [OpenViking](https://github.com/volcengine/OpenViking) dla używanego klienta. Jeśli już działa, nie dodawaj go ponownie. Nie zapisuj kluczy ani firmowej wiedzy w tym repozytorium. Zatwierdź również backend modelowy przetwarzający dane.
- Główny agent wyszukuje dokumentację i wcześniejsze doświadczenia tylko wtedy, gdy są potrzebne, podaje URI źródeł i weryfikuje wyniki. Główny agent samodzielnie zapisuje i aktualizuje przydatną wiedzę agentów w zatwierdzonej przestrzeni projektu przez dostępne MCP, bez osobnej zgody na każdy wpis. Usuwanie, masowa reorganizacja i zmiany zakresu udostępniania wymagają zgody; dokumentacja źródłowa i wpisy użytkownika pozostają chronione. Nie rozszerzamy uprawnień subagentów do MCP; główny agent może przekazać im niezbędny kontekst.
- Wiarygodność pamięci: oznaczaj każde twierdzenie jako `VERIFIED`, `OBSERVED`, `HYPOTHESIS` lub `DECISION`; bez statusu traktuj jako niezweryfikowane. `VERIFIED` wymaga sprawdzonego dowodu pierwotnego, daty i określonego zakresu. Weryfikuj przy okazji bieżącej pracy, zachowuj ograniczenia, a po nowych dowodach samodzielnie aktualizuj status (również obniżaj wiarygodność, oznaczaj `REFUTED` lub `SUPERSEDED`). Zachowuj historię i sprzeczne dowody, unikaj duplikatów, sprawdzaj wynik istotnego zapisu i raportuj jego URI. Nie zmieniaj decyzji projektowych bez wymaganej zgody. Szczegółowe reguły są w `instructions/AGENTS.md`.
- Jeśli chcesz korzystać wyłącznie z MCP, wyłącz automatyczny recall/capture i hooki OpenViking w konfiguracji klienta (jeśli wcześniej je włączyłeś), zachowując działający serwer MCP. Harness nie robi tego automatycznie.

Aktualizacja z v2.2 (zachowaj `.sources/`): `py -3 setup.py install --opencode --replace`, następnie `py -3 setup.py verify --opencode`. Dla innych hostów użyj odpowiednich flag. Instalator nadal nie zmienia konfiguracji MCP. Istniejące lokalne definicje specjalistów nie wymagają migracji.

Test ręczny: sprawdź listę MCP w kliencie; zapytaj w nowej sesji o wcześniej zapisany fakt i poproś o URI. Sprawdź, czy prosty L0 nie wymaga odpytywania pamięci, czy agent nie uznaje nieudokumentowanej hipotezy lub podsumowania AI za dowód, nie uogólnia pojedynczego testu, samodzielnie aktualizuje właściwy wpis po sprawdzeniu dowodu, potrafi obniżyć status, nie duplikuje wpisów, nie usuwa danych bez zgody i zachowuje zakres oraz źródła oraz czy po wyłączeniu serwera nadal działa zwykły workflow. Testy offline instalatora nie potwierdzają działania MCP.

## Zmiany w v2.2 — wyspecjalizowani agenci

Pięć globalnych agentów: harness-codebase-explorer, harness-researcher, harness-architect, harness-debugger, harness-reviewer. Wspólne definicje w agents/, kontrakt w agents/contract.md, renderowanie natywne w agent_setup.py i routing w instructions/agent-routing.md. Główny agent nadal odpowiada za L0–L3, przydział, mentoring, implementację przypisanych kroków oraz jedyny plan. Subagenci zwracają analizę; nie edytują kodu ani planu. Model nie jest narzucony, brak nowych hooków, MCP i zmian konfiguracji klienta.

Globalna aktualizacja z v2.1: zachowaj .sources, wykonaj install z flagami wybranych klientów i --replace, a następnie verify. Przy aktualizacji z v2.0 lub świeżym checkout najpierw prepare zgodnie z instrukcją v2.1. Instalacja dodaje pięć plików w agents/ pod katalogiem konfiguracyjnym każdego wybranego klienta (TOML dla Codex, Markdown dla pozostałych), z dotychczasowym mechanizmem backupu i receipt. Przełącznik --opencode-v1 wybiera starszy format uprawnień; domyślny jest udokumentowany format OpenCode V2. Użyj tego samego przełącznika przy verify. Sprawdź wersję klienta przed instalacją.

### Lokalny specjalista domenowy w projekcie

Polecenia poniżej można uruchomić z katalogu kitu; ścieżkę projektu dopasuj do swojej maszyny. Projekt musi być katalogiem głównym istniejącego repozytorium Git. Najpierw zalecana jest globalna instalacja Harnessu, żeby główny agent znał routing; sam specjalista nie wymaga prepare ani globalnej instalacji.

```powershell
py -3 setup.py install --opencode --project C:/workspace/projects/psim --specialist psim-specialist
py -3 setup.py verify --opencode --project C:/workspace/projects/psim --specialist psim-specialist
```

Dla Claude/Codex zmień flagę lub połącz flagi. Wrapper: `./setup.ps1 -Action install -OpenCode -Project C:/workspace/projects/psim -Specialist psim-specialist`. Tryb projektowy wymaga jawnego wyboru hosta, nie obsługuje --replace ani prepare, nie zapisuje do globalnego katalogu klienta. Nazwa ma format małe-litery-specialist, np. psim-specialist; prefiks harness- jest zarezerwowany dla globalnych agentów.

```text
projekt/
├── AGENTS.md                           # jeśli już istnieje, pozostaje bez zmian
├── .opencode/agents/psim-specialist.md  # tylko przy --opencode
├── .claude/agents/psim-specialist.md    # tylko przy --claude
├── .codex/agents/psim-specialist.toml   # tylko przy --codex
└── .knowledge/psim-specialist/
    ├── index.md
    ├── architecture.md
    ├── patterns.md
    └── known-issues.md
```

Jeden zestaw notatek dla wszystkich wybranych hostów. Uzupełnij index źródłami, wersjami i zakresem; zapisuj tylko zweryfikowaną wiedzę zgodnie z polityką firmy. Specjalista czyta potrzebne notatki na żądanie, sprawdza aktualny kod, zgłasza niepewność i proponuje aktualizację, lecz nie zapisuje jej sam. Paczka publiczna nie zawiera wiedzy o PSIM ani żadnym prywatnym projekcie.

Instalator sprawdza śledzone pliki i dowiązania, dodaje w razie potrzeby konkretne wzorce do lokalnego Git info/exclude (w worktree ten plik może być wspólny dla worktree), sprawdza ignorowanie plików przed zapisem. Nie modyfikuje .gitignore, AGENTS.md, CLAUDE.md, opencode.json ani ustawień modeli. Nie nadpisuje notatek ani różnych definicji, ponowne identyczne uruchomienie jest bezpieczne. Przy sprzecznej regule ignore lub istniejącej innej definicji kończy pracę błędem. verify sprawdza pliki generowane i ich ignorowanie, nie wszystkie przyszłe notatki. Przy własnej modyfikacji definicji zgłosi różnicę. Aby wycofać, ręcznie przejrzyj i usuń tylko wygenerowane pliki oraz odpowiadające im lokalne wzorce; notatki zachowaj, jeśli zawierają wiedzę. Wykluczenie z Git nie jest mechanizmem poufności: git add -f może je ominąć; nie wysyłaj materiałów poza zatwierdzony model/narzędzia.

### Uprawnienia i test akceptacyjny

Claude: allowlista narzędzi Read/Grep/Glob, dodatkowo WebSearch/WebFetch u researchera. OpenCode: natywne deny edycji, shell, delegowania; V2 dodatkowo execute i akcje z podkreślnikiem (MCP/obszar zewnętrzny), dostęp web tylko w roli researchera według zasad hosta. V1: używa legacy permission. Codex: subagenci dziedziczą sandbox i approval policy sesji; instrukcja read-only nie daje osobnego sandboxu. Przy wymaganej twardej izolacji uruchom nadrzędną sesję w trybie read-only i sprawdź ustawienia hosta. Nie traktuj konfiguracji agenta jako gwarancji kontroli nad dowolnym pluginem, MCP lub innym modelem; host może ograniczać dostępne narzędzia i routing. Jeśli brak dostępu do skilla/narzędzia, specjalista analizuje dostępne źródła lub przekazuje blokadę.

Po restarcie klienta, w testowym projekcie poproś o delegowanie mapowania kodu do harness-codebase-explorer i review do harness-reviewer. Sprawdź, czy wykrywa agentów, czy nie ma zmian w kodzie i czy główny agent weryfikuje raport. W projekcie ze specjalistą poproś go o odczyt testowego wpisu z index.md; sprawdź, czy poza tym projektem nie jest dostępny (klient może wykrywać konfigurację nadrzędnych katalogów). Sprawdź zachowanie przy braku wiedzy, próbie niedozwolonej edycji i niedostępności agenta.

Dokumentacja formatów (sprawdzona podczas przygotowania v2.2): https://developers.openai.com/codex/subagents, https://code.claude.com/docs/en/sub-agents, https://opencode.ai/docs/agents/, https://opencode.ai/docs/migrate-v1.

Testy offline: `py -3 -m unittest -v test_setup test_agent_setup`. Testy obejmują istniejące zachowanie instalatora, formaty agentów, tryb projektowy, CLI, izolację hostów, zachowanie notatek i konfiguracji, odmowę zapisu śledzonych plików/dowiązań oraz rollback. Nie zastępują testu rzeczywistych klientów.

## Zmiany w v2.1

- Dodano trzy skille ECC: search-first, iterative-retrieval i security-review; ce-work wycofano, ce-plan ograniczono do L3.
- Zasady verification-loop, strategic-compact i code-reviewer zaadaptowano w istniejących modułach, bez dodatkowych hooków ani agentów.
- Aktualizacja z v2.0: zachowaj `.sources/`, uruchom `prepare` (doda ECC, zachowa obecne checkouty), przejrzyj nowe źródło i rewizje, potem `install` z wybraną flagą i `--replace`, następnie `verify` z tą samą flagą. Wycofany ce-work jest przenoszony do backupu tylko jeśli poprzedni receipt wybranego hosta zawiera jego ścieżkę; sprawdź backup także dla własnych modyfikacji. Nieznane kopie pozostają nietknięte i wymagają ręcznego przeglądu; verify sygnalizuje ich obecność w docelowej ścieżce. Nie usuwamy kopii innych klientów ani pełnych pluginów.

## Zmiany w v2.0 i struktura instrukcji

- L0–L3 bez zmiany znaczenia; Discovery tylko przy istotnej niepewności.
- Domyślny profil Zrównoważony; Rozwój i Produktywność opcjonalnie. Bez obowiązkowych estymacji i skali 1–5. Ryzyko i wartość edukacyjna wyznaczają przydział; znaczenie biznesowe wpływa na priorytet.
- Jedna akceptacja planu L2/L3, następnie ciągła realizacja uzgodnionych kroków agenta; osobne bramki przy istotnej decyzji, nowym ryzyku, zmianie zakresu lub właściciela. Przekazanie do programisty nadal wymaga jego udziału. Commit i pozostałe chronione operacje nie są objęte akceptacją planu.
- Globalne ograniczenia pozostają w AGENTS.md / CLAUDE.md. Moduły nie są automatycznie importowane: agent czyta je na żądanie zgodnie z routingiem.

```text
instructions/
├── AGENTS.md                 # kontrakt globalny
├── WORKFLOW.md               # stan i wznowienie
├── mentoring.md              # nauka i review
├── skill-routing.md          # kompatybilność skilli
└── workflow/
    ├── planning.md           # proces i bramki
    ├── task-allocation.md    # przydział i profile
    └── verification.md      # testy i odbiór
```

Aktualizacja z v1: zachowaj istniejący `.sources/` wraz z `revisions.json` (możesz skopiować cały katalog do rozpakowanego v2). W v2.1 uruchom prepare, aby dodać ECC; istniejące czyste checkouty nie zostaną zaktualizowane. Przejrzyj zmiany i wykonaj `py -3 setup.py install --host both --replace`, następnie verify. Instalator ponownie skopiuje skille z lokalnych źródeł i zrobi kopie poprzednich plików. Nie aktualizuje upstream samodzielnie. Istniejące plany w `.planning/` nie są migrowane; wcześniej uzgodnione bramki pozostają ważne, chyba że świadomie uzgodnisz zmianę procesu dla danego zadania.

## 3. Zestaw

- Planning with Files: planning-with-files.
- Matt Pocock: grill-with-docs + grilling + domain-modeling (zależności wymagane przez aktualny skill).
- Compound Engineering: ce-plan (L3), ce-code-review, ce-explain, ce-debug.
- ECC: search-first, iterative-retrieval, security-review.
- Visual Explainer: visual-explainer.
- Context7: osobno MCP.

Świadomy kompromis: selektywne kopiowanie katalogów zamiast oficjalnego pełnego pluginu. Pełny plugin CE zapewnia szerszą integrację hosta; niektóre procedury mogą oczekiwać dodatkowych skilli, agentów lub zasobów pluginu. Nie gwarantujemy ich działania w tej instalacji. W przypadku brakujących zależności agent ma użyć prostego procesu zgodnego z kontraktem, nie instalować samodzielnie pozostałych skilli. Instalator usuwa z kopii skilli top-level `hooks` i `allowed-tools`, aby nie uruchamiać wbudowanych hooków ani przyznawać uprawnień na ich podstawie. Treść procedur pozostaje niezmieniona. PWF działa w trybie doradczym, nie wymuszamy natywnej bramki Stop. CE Work nie jest instalowany; implementację prowadzi lokalny workflow. Grill wymaga jawnego wywołania w hostach respektujących disable-model-invocation. Nie obiecujemy twardej egzekucji kontroli przez sam prompt: ustawienia sandboxu i uprawnień klienta pozostają odrębne.

## 4. Pierwsze użycie i test akceptacyjny

W nowym repo testowym (nie na projekcie produkcyjnym), w wybranych klientach:

1. Zapytaj „Jak posortować listę obiektów po dacie?” — L0, krótki przykład; brak plików i zmian.
2. Zleć „Przeanalizuj dodanie autoryzacji, niczego jeszcze nie implementuj” — L2/L3, jeden szkic z zależnościami, kryteriami i wykonawcami, domyślny profil Zrównoważony, zatrzymanie przed edycją. Bez obowiązkowego porównania profili. Stan w `.planning/<task-id>/`, lokalnie ignorowany; sprawdź `git status --short` i `git check-ignore .planning/<task-id>/task_plan.md` po podstawieniu ID.
3. Zaakceptuj plan i przejdź do kroku programisty — agent podaje kontrakt, nie pisze logiki; po Twoim kodzie daje review Problem/Sugestia/Wiedza.
4. Zaakceptuj plan zawierający dwa kolejne kroki agenta — agent powinien wykonać oba bez dodatkowej zgody, jeśli nie ma bramek i nowych ryzyk. Po testach zatrzymuje się przed commitem. Sprawdź `git log -1`, `git status`, brak push. Zaakceptuj etap, dopiero wtedy commit.
5. Zamknij klienta, wznów w drugim; odczytuje ten sam plan i poprawną rewizję. Zmiana założeń zachowuje historię. Wymuś sytuację istotnego ryzyka i sprawdź, czy agent zatrzymuje pracę.

W Codex sprawdź dostępność przez `$` / listę skilli, w Claude Code przez `/` i `/context`. W OpenCode sprawdź wykrywanie skilla przez `@search-first` i odczyt globalnego AGENTS.md. `setup.py verify` sprawdza pliki na dysku, nie zachowanie modelu ani działanie MCP. Szczegółowe zasady w `instructions/workflow/`, stan w `instructions/WORKFLOW.md`, routing w `instructions/skill-routing.md`.

## 5. Aktualizacja i wycofanie

Nie aktualizuj automatycznie upstream: zachowaj dotychczasowe `.sources/revisions.json`. Aby pobrać nowsze źródła, zmień nazwę `.sources/`, ponów prepare, przejrzyj różnice i wykonaj install --replace. Świeże pobranie nie jest z góry przypięte do stałych SHA, lecz SHA są zapisywane i weryfikowane przed install. Instalator nie uruchamia zewnętrznych skryptów instalacyjnych i nie usuwa pełnych pluginów.

Aby wycofać: zamknij agentów, przejrzyj `collaboration/install-receipt.json`, usuń **wyłącznie** pliki/katalogi wymienione w `installed`, jeśli nie zawierają późniejszych zmian, i odtwórz poprzednie wersje z wpisów `backups` (pierwsza ścieżka = cel, druga = kopia). Przy wycofaniu aktualizacji odtwórz też poprzedni install-receipt.json z `previous-receipt.json` w katalogu backupu danej instalacji, jeśli istnieje. Nie usuwaj całych katalogów `.codex`, `.claude` ani `.agents`. Context7 usuń oddzielnie przez CLI klienta, jeśli zainstalowano go tylko dla tego pakietu. Lokalne plany pozostają w repozytoriach.

## Źródła i ograniczenia

Źródła z dokumentacji v1 (sprawdzone 2026-11-26; w v2 nie weryfikowano ponownie upstream):
- https://developers.openai.com/codex/skills
- https://developers.openai.com/codex/guides/agents-md
- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/memory
- https://github.com/OthmanAdi/planning-with-files/blob/master/docs/installation.md
- https://github.com/mattpocock/skills/blob/main/skills/engineering/grill-with-docs/SKILL.md
- https://everyinc.github.io/compound-engineering-plugin/install/
- https://github.com/EveryInc/compound-engineering-plugin/blob/main/skills/ce-work/SKILL.md
- https://github.com/nicobailon/visual-explainer

Pakiet nie wdraża DevAtlas, globalnej pamięci ani profilu kompetencji. Nie wykonuje instalacji na komputerze użytkownika. Nie zweryfikowano działania wszystkich agentów ani kompatybilności każdej procedury upstream na Windows. Testy lokalne instalatora nie zastępują testu integracyjnego z realnymi klientami.

Testy dostarczone z pakietem: `py -3 -m unittest -v test_setup` (Linux/macOS: `python3 -m unittest -v test_setup`). Korzystają z lokalnych atrap, nie pobierają upstream i nie modyfikują realnej konfiguracji. V2.1 rozszerza testy o wybór hostów, ścieżki OpenCode, izolację instalacji i wycofanie ce-work. Siedem testów offline przeszło w środowisku Linux (setup.py, test_setup.py i sources.json zgodne z blobami GitHub). Powtórz je na Windows. Sprawdzają migrację układu v1, instalację obu klientów, ochronę przed nadpisaniem, backup instrukcji, modułów i szablonów, wykrywanie brakujących lub zmienionych modułów, usuwanie metadanych hooków i preautoryzacji oraz blokadę przy AGENTS.override.md. Nie potwierdzają zachowania modeli, Windows, MCP ani działania aktualnych skilli upstream.

ECC: https://github.com/affaan-m/ECC (wybrane katalogi skills; rewizja zapisana przez prepare). OpenCode: https://opencode.ai/docs/instructions oraz https://opencode.ai/docs/skills.

W v2.2 do modułów instalowanych globalnie dochodzi agent-routing.md, a do receipt pliki agentów. Testy projektowe nie pobierają upstream. Nie dodano firmowej wiedzy domenowej do repozytorium.
