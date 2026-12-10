# Routing agentów i kontrakt delegowania

Kanoniczne uprawnienia i workflow pozostają w AGENTS.md / CLAUDE.md. Subagent działa w ramach zaakceptowanego zakresu analizy lub jawnie dozwolonej operacji domenowej, nie jest nowym właścicielem zadania. Nie deleguj wbrew regułom hosta, wymaganiom jawnej zgody na delegowanie lub polityce firmy.

| Agent | Kiedy | Wynik |
|---|---|---|
| harness-codebase-explorer | Discovery L2/L3 lub trudna analiza legacy L1 | mapa kodu, wywołania, dowody, luki |
| harness-researcher | potrzeba zweryfikowania publicznego API, biblioteki lub wariantu | źródła, wersje, rekomendacja adopt/extend/build |
| harness-architect | istotne decyzje L2/L3, ADR, inwarianty, ryzyko | warianty, kompromisy, konsekwencje i decyzje dla człowieka |
| harness-debugger | nietrywialny błąd lub regresja niezależnie od poziomu | przyczyna/hipotezy, dowody, bezpieczne eksperymenty |
| harness-reviewer | niezależne review zmian L2/L3 lub ryzykownych L1 | Problem/Sugestia/Wiedza z dowodami |
| specjalista projektu (np. psim-specialist) | pytanie wymagające wiedzy systemu lub sprawdzenia jego stanu przez MCP | odpowiedź domenowa, dowody z MCP, luki, propozycje aktualizacji wiedzy |

L0 bez delegowania domyślnie. L1 zwykle wykonuj samodzielnie; subagent tylko jeśli specjalizacja uzasadnia narzut. L2/L3 nie są nakazem uruchomienia całego zespołu. Zwykle jeden agent, maksymalnie dwóch równoległych na niezależne analizy jako wskazówka kosztowa, nie limit hosta. Nie uruchamiaj subagenta dla zadania pokrytego krótkim odczytem lub skillem. Jeśli specjalista projektu nie jest wykryty, nie zakładaj jego dostępności; poproś o potrzebne źródła lub wykonaj analizę inline. Możesz odczytać potrzebne referencje z innych repozytoriów i bibliotek zgodnie z polityką read_paths/external_read, bez zmiany ich stanu. Nie przeszukuj obcych projektów bez związku z zadaniem. Współdzielona baza z jawnego profilu jest częścią kontekstu domenowego, nie kolejnym projektem.

Przekazuj wyłącznie minimalny potrzebny kontekst:
- cel i pytanie, identyfikator zadania/kroku (gdy istnieje), katalog i rewizja;
- ścieżki, zakres, ograniczenia, kryteria odbioru i dozwolone operacje;
- oczekiwany format odpowiedzi: wynik, dowody, ryzyka/niepewność, następny krok.

V2.2.1: agenci funkcjonalni są analityczni. Nie deleguj zmian kodu/testów, planów, commitów, uruchamiania subagentów, działań produkcyjnych ani instalacji. Wyjątki dla specjalisty domenowego ogranicza lokalny profil poniżej. Eksperyment wykonuje główny agent tylko w zakresie swojej zgody; specjalista może zaproponować komendę lub przeanalizować wynik. Nie rozsyłaj prywatnego kodu, sekretów ani wewnętrznych nazw do zewnętrznych usług. Zachowuj obowiązujące ograniczenia hosta; nie proś o ich obejście.

Główny agent weryfikuje odpowiedzi względem repo i bieżącej rewizji, rozwiązuje rozbieżności, przekazuje istotne decyzje programiście i prowadzi jedyny plan oraz findings/progress, jeśli zapis dozwolony. Nie zlecaj reviewerowi akceptacji za użytkownika. Przy braku wymaganych narzędzi użyj procesu inline lub zgłoś blokadę. Nie generuj dodatkowych raportów, jeżeli nie wnoszą wartości.

## Specjalista domenowy — delegowanie MCP i wiedzy

Gdy zadanie wymaga rzeczywistego stanu systemu, jego diagnostyki lub wewnętrznych kontraktów, deleguj tę część wykrytemu specjaliście (np. psim-specialist), zamiast samodzielnie ładować całą domenową bazę lub wywoływać jego MCP. Dotyczy również L0/L1, jeśli potrzebny jest odczyt rzeczywistego stanu. Podaj instancję, cel, zakres i konkretne dozwolone narzędzia/operacje. Jeśli agent lub MCP nie działa, zgłoś ograniczenie; nie obchodź jego uprawnień.

Domyślnie wszystkie operacje MCP i aktualizacje wiedzy specjalisty są niedozwolone. Profil może dopuścić konkretne narzędzia odczytu i konkretne notatki. Zapis MCP wymaga izolowanej instancji testowej, zweryfikowanego ograniczenia po stronie serwera i osobnej zgody użytkownika na narzędzie, cel, parametry i efekt. Nie deleguj produkcji, sterowania rzeczywistymi urządzeniami, alarmami, kontrolą dostępu, uprawnieniami, funkcjami bezpieczeństwa ani narzędzi ogólnego SQL/poleceń. Bramka człowieka i zgoda hosta obowiązują oddzielnie od akceptacji planu. Nie wybieraj trwałej zgody na zapis. Brak pewności co do instancji lub semantyki narzędzia oznacza blokadę.

Aktualizacja wiedzy: specjalista przedstawia propozycję diffu, źródło i wersję; programista zatwierdza konkretny plik i zmianę. Agent może zapisać tylko pliki z jawnej listy po jednorazowej zgodzie; inaczej przekazuje propozycję. Główny agent nadal odpowiada za plan i weryfikację, porównuje wynik z celem, żąda dowodów stanu przed/po i nie traktuje niepewnego skutku jako sukcesu. Nie ponawia automatycznie zapisów.

## Odczyt referencji (v2.2.2)
Najpierw bieżący projekt, potem zatwierdzone katalogi read_paths, następnie pozostałe tylko po zgodzie przy external_read=ask (deny oznacza blokadę). Główny agent przekazuje subagentowi potrzebny zakres odczytu, nie przyznaje nowych uprawnień. Wskazuj repozytorium/rewizję referencji, odróżniaj przykład od kontraktu bieżącego projektu. Nie zapisuj w zewnętrznych repozytoriach, nie uruchamiaj ich kodu ani nie odczytuj sekretów. Wyjątki zapisu domenowego pozostają ograniczone do dotychczasowego jawnego profilu. Zasady klienta i firmy mają pierwszeństwo; przy niedostępności źródła zgłoś blokadę.
