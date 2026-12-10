# Agent Workflow Kit 2.1 — Codex + Claude Code + OpenCode

Cel: adaptacyjna współpraca programisty z agentem; rozwój, zrozumienie, samodzielność i produktywność. Nie instalujemy pełnych frameworków ani własnych skilli. Pakiet zawiera krótki globalny kontrakt, moduły ładowane na żądanie, routing, szablony, instalator i selektywny manifest publicznych źródeł. Nie zawiera kodu upstream — pobierany jest w kroku prepare, następnie możesz go przejrzeć. Instalator kopiuje całe katalogi wybranych skilli z referencjami i skryptami; nie uruchamia ich. Dwanaście katalogów skilli, w tym trzy z ECC; ce-work wycofano.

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
