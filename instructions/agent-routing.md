# Routing agentów i kontrakt delegowania

Kanoniczne uprawnienia i workflow pozostają w AGENTS.md / CLAUDE.md. Subagent jest wykonawcą w ramach zaakceptowanego zakresu analizy, nie nowym właścicielem zadania. Nie deleguj wbrew regułom hosta, wymaganiom jawnej zgody na delegowanie lub polityce firmy.

| Agent | Kiedy | Wynik |
|---|---|---|
| harness-codebase-explorer | Discovery L2/L3 lub trudna analiza legacy L1 | mapa kodu, wywołania, dowody, luki |
| harness-researcher | potrzeba zweryfikowania publicznego API, biblioteki lub wariantu | źródła, wersje, rekomendacja adopt/extend/build |
| harness-architect | istotne decyzje L2/L3, ADR, inwarianty, ryzyko | warianty, kompromisy, konsekwencje i decyzje dla człowieka |
| harness-debugger | nietrywialny błąd lub regresja niezależnie od poziomu | przyczyna/hipotezy, dowody, bezpieczne eksperymenty |
| harness-reviewer | niezależne review zmian L2/L3 lub ryzykownych L1 | Problem/Sugestia/Wiedza z dowodami |
| specjalista projektu (np. psim-specialist) | pytanie wymagające wiedzy konkretnego systemu | odpowiedź domenowa, źródła, luki, propozycje aktualizacji notatek |

L0 bez delegowania domyślnie. L1 zwykle wykonuj samodzielnie; subagent tylko jeśli specjalizacja uzasadnia narzut. L2/L3 nie są nakazem uruchomienia całego zespołu. Zwykle jeden agent, maksymalnie dwóch równoległych na niezależne analizy jako wskazówka kosztowa, nie limit hosta. Nie uruchamiaj subagenta dla zadania pokrytego krótkim odczytem lub skillem. Jeśli specjalista projektu nie jest wykryty, nie zakładaj jego dostępności; poproś o potrzebne źródła lub wykonaj analizę inline. Nie przechodź do innego repo ani nie czytaj cudzej bazy wiedzy.

Przekazuj wyłącznie minimalny potrzebny kontekst:
- cel i pytanie, identyfikator zadania/kroku (gdy istnieje), katalog i rewizja;
- ścieżki, zakres, ograniczenia, kryteria odbioru i dozwolone operacje;
- oczekiwany format odpowiedzi: wynik, dowody, ryzyka/niepewność, następny krok.

V2.2: wszyscy specjaliści są analityczni. Nie deleguj im zapisów, zmian kodu/testów, planów, commitów, uruchamiania subagentów, działań produkcyjnych ani instalacji. Eksperyment wykonuje główny agent tylko w zakresie swojej zgody; specjalista może zaproponować komendę lub przeanalizować wynik. Nie rozsyłaj prywatnego kodu, sekretów ani wewnętrznych nazw do zewnętrznych usług. Zachowuj obowiązujące ograniczenia hosta; nie proś o ich obejście.

Główny agent weryfikuje odpowiedzi względem repo i bieżącej rewizji, rozwiązuje rozbieżności, przekazuje istotne decyzje programiście i prowadzi jedyny plan oraz findings/progress, jeśli zapis dozwolony. Nie zlecaj reviewerowi akceptacji za użytkownika. Przy braku wymaganych narzędzi użyj procesu inline lub zgłoś blokadę. Nie generuj dodatkowych raportów, jeżeli nie wnoszą wartości.
