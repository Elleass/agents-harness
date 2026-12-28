# Routing agentów i kontrakt delegowania

Kanoniczne uprawnienia i workflow pozostają w AGENTS.md / CLAUDE.md. Subagent działa w ramach zaakceptowanego zakresu analizy lub jawnie dozwolonej operacji domenowej, nie jest nowym właścicielem zadania. Nie deleguj wbrew regułom hosta, wymaganiom jawnej zgody na delegowanie lub polityce firmy.

| Agent | Kiedy | Wynik |
|---|---|---|
| harness-codebase-explorer | Discovery L2/L3 lub trudna analiza legacy L1 | mapa kodu, wywołania, dowody, luki |
| harness-researcher | potrzeba zweryfikowania publicznego API, biblioteki lub wariantu | źródła, wersje, rekomendacja adopt/extend/build |
| harness-architect | istotne decyzje L2/L3, ADR, inwarianty, ryzyko | warianty, kompromisy, konsekwencje i decyzje dla człowieka |
| harness-debugger | nietrywialny błąd lub regresja niezależnie od poziomu | przyczyna/hipotezy, dowody, bezpieczne eksperymenty |
| harness-reviewer | niezależne review zmian L2/L3 lub ryzykownych L1 | Problem/Sugestia/Wiedza z dowodami |
| local-worker (opcjonalny) | ograniczony, odwracalny krok już przydzielony AI; wg task-allocation.md | STATUS i dowody, jeden jawnie wskazany artefakt |
| specjalista projektu (np. psim-specialist) | pytanie wymagające wiedzy systemu lub sprawdzenia jego stanu przez MCP | odpowiedź domenowa, dowody z MCP, luki, propozycje aktualizacji wiedzy |

L0 bez delegowania domyślnie. L1 zwykle wykonuj samodzielnie; subagent tylko jeśli specjalizacja uzasadnia narzut. L2/L3 nie są nakazem uruchomienia całego zespołu. Zwykle jeden agent, maksymalnie dwóch równoległych na niezależne analizy jako wskazówka kosztowa, nie limit hosta. Nie uruchamiaj subagenta dla zadania pokrytego krótkim odczytem lub skillem. Jeśli specjalista projektu nie jest wykryty, nie zakładaj jego dostępności; poproś o potrzebne źródła lub wykonaj analizę inline. Nie przechodź do innego repo ani nie czytaj cudzej bazy wiedzy. Współdzielona baza z jawnego profilu jest częścią kontekstu domenowego, nie kolejnym projektem.

Przekazuj wyłącznie minimalny potrzebny kontekst:
- cel i pytanie, identyfikator zadania/kroku (gdy istnieje), katalog i rewizja;
- ścieżki, zakres, ograniczenia, kryteria odbioru i dozwolone operacje;
- oczekiwany format odpowiedzi: wynik, dowody, ryzyka/niepewność, następny krok.

Agenci funkcjonalni są analityczni; wyjątek wykonawczy dotyczy tylko jawnie skonfigurowanego local-worker. Innym agentom funkcjonalnym nie deleguj zmian kodu/testów; żadnemu subagentowi nie deleguj zmian planów, commitów, uruchamiania subagentów, działań produkcyjnych ani instalacji. Wyjątki dla specjalisty domenowego ogranicza lokalny profil poniżej. Eksperyment wykonuje główny agent tylko w zakresie swojej zgody; specjalista może zaproponować komendę lub przeanalizować wynik. Nie rozsyłaj prywatnego kodu, sekretów ani wewnętrznych nazw do zewnętrznych usług. Zachowuj obowiązujące ograniczenia hosta; nie proś o ich obejście.

## Worker — ograniczone wykonanie (opcjonalny OpenCode)
- Skorzystaj tylko jeśli local-worker jest skonfigurowany i dostępny, a krok należy do AI. Odczytaj `collaboration/local-worker.md` oraz `workflow/task-allocation.md`. Nie zmieniaj lokalnego modelu, uprawnień ani profilu klienta. Natywne uprawnienia mogą być szersze od kontraktu — instrukcje nie stanowią sandboxu.
- Jedno zlecenie = jedno działanie lub jeden jawny plik do edycji; dla analizy przekaż ograniczony zestaw źródeł. Przekazuj polecenia i oczekiwany wynik po angielsku, lokalizację, rewizję, allowlistę zapisu, kryterium sprawdzenia, gotową bezpieczną komendę gdy potrzebna. Nie przekazuj sekretów, surowych logów ani całej sesji.
- Gdy zadanie jest drobne, model lokalny powolny lub operacja na ścieżce krytycznej, wykonaj ją inline. Maksymalnie jeden Worker naraz domyślnie, jedna uzasadniona korekta po blokadzie. Bez STATUS traktuj wynik jako NEEDS_REVIEW.
- Supervisor sprawdza realny diff, status repo i dowody po delegacji; nie uznaje samego STATUS za odbiór. Przy L2/L3 lub ryzykownym L1 zleca niezależne review istniejącemu reviewerowi w razie dostępności albo zapisuje powód, że weryfikacja inline wystarcza/agent niedostępny. Artefakt review umieść w jawnym katalogu w zakresie projektu, ignorowanym przez Git, nie w ulotnym lub niedostępnym temp. Nie kopiuj pełnych logów.

Główny agent weryfikuje odpowiedzi względem repo i bieżącej rewizji, rozwiązuje rozbieżności, przekazuje istotne decyzje programiście i prowadzi jedyny plan oraz findings/progress, jeśli zapis dozwolony. Nie zlecaj reviewerowi akceptacji za użytkownika. Przy braku wymaganych narzędzi użyj procesu inline lub zgłoś blokadę. Nie generuj dodatkowych raportów, jeżeli nie wnoszą wartości.

## Specjalista domenowy — delegowanie MCP i wiedzy

Gdy zadanie wymaga rzeczywistego stanu systemu, jego diagnostyki lub wewnętrznych kontraktów, deleguj tę część wykrytemu specjaliście (np. psim-specialist), zamiast samodzielnie ładować całą domenową bazę lub wywoływać jego MCP. Dotyczy również L0/L1, jeśli potrzebny jest odczyt rzeczywistego stanu. Podaj instancję, cel, zakres i konkretne dozwolone narzędzia/operacje. Jeśli agent lub MCP nie działa, zgłoś ograniczenie; nie obchodź jego uprawnień.

Domyślnie wszystkie operacje MCP i aktualizacje wiedzy specjalisty są niedozwolone. Profil może dopuścić konkretne narzędzia odczytu i konkretne notatki. Zapis MCP wymaga izolowanej instancji testowej, zweryfikowanego ograniczenia po stronie serwera i osobnej zgody użytkownika na narzędzie, cel, parametry i efekt. Nie deleguj produkcji, sterowania rzeczywistymi urządzeniami, alarmami, kontrolą dostępu, uprawnieniami, funkcjami bezpieczeństwa ani narzędzi ogólnego SQL/poleceń. Bramka człowieka i zgoda hosta obowiązują oddzielnie od akceptacji planu. Nie wybieraj trwałej zgody na zapis. Brak pewności co do instancji lub semantyki narzędzia oznacza blokadę.

Aktualizacja wiedzy: specjalista przedstawia propozycję diffu, źródło i wersję; programista zatwierdza konkretny plik i zmianę. Agent może zapisać tylko pliki z jawnej listy po jednorazowej zgodzie; inaczej przekazuje propozycję. Główny agent nadal odpowiada za plan i weryfikację, porównuje wynik z celem, żąda dowodów stanu przed/po i nie traktuje niepewnego skutku jako sukcesu. Nie ponawia automatycznie zapisów.
