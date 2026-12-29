# Routing agentów i kontrakt delegowania

Kanoniczne uprawnienia i workflow pozostają w AGENTS.md / CLAUDE.md. Subagent działa w ramach zaakceptowanego zakresu analizy lub jawnie dozwolonej operacji domenowej, nie jest nowym właścicielem zadania. Nie deleguj wbrew regułom hosta, wymaganiom jawnej zgody na delegowanie lub polityce firmy.

| Agent | Kiedy | Wynik |
|---|---|---|
| harness-codebase-explorer | Discovery L2/L3 lub trudna analiza legacy L1 | mapa kodu, wywołania, dowody, luki |
| harness-researcher | potrzeba zweryfikowania publicznego API, biblioteki lub wariantu | źródła, wersje, rekomendacja adopt/extend/build |
| harness-architect | istotne decyzje L2/L3, ADR, inwarianty, ryzyko | warianty, kompromisy, konsekwencje i decyzje dla człowieka |
| harness-debugger | nietrywialny błąd lub regresja niezależnie od poziomu | przyczyna/hipotezy, dowody, bezpieczne eksperymenty |
| harness-reviewer | niezależne review zmian L2/L3 lub ryzykownych L1 | Problem/Sugestia/Wiedza z dowodami |
| harness-implementer (zewnętrzny AGY, opt-in) | ograniczony, zaakceptowany krok AI o niskim ryzyku i jednoznacznych kryteriach | patch, lista plików, statystyki, ograniczenia |
| specjalista projektu (np. psim-specialist) | pytanie wymagające wiedzy systemu lub sprawdzenia jego stanu przez MCP | odpowiedź domenowa, dowody z MCP, luki, propozycje aktualizacji wiedzy |

L0 bez delegowania domyślnie. L1 zwykle wykonuj samodzielnie; subagent tylko jeśli specjalizacja uzasadnia narzut. L2/L3 nie są nakazem uruchomienia całego zespołu. Zwykle jeden agent, maksymalnie dwóch równoległych na niezależne analizy jako wskazówka kosztowa, nie limit hosta. Nie uruchamiaj subagenta dla zadania pokrytego krótkim odczytem lub skillem. Jeśli specjalista projektu nie jest wykryty, nie zakładaj jego dostępności; poproś o potrzebne źródła lub wykonaj analizę inline. Nie przechodź do innego repo ani nie czytaj cudzej bazy wiedzy. Współdzielona baza z jawnego profilu jest częścią kontekstu domenowego, nie kolejnym projektem.

Przekazuj wyłącznie minimalny potrzebny kontekst:
- cel i pytanie, identyfikator zadania/kroku (gdy istnieje), katalog i rewizja;
- ścieżki, zakres, ograniczenia, kryteria odbioru i dozwolone operacje;
- oczekiwany format odpowiedzi: wynik, dowody, ryzyka/niepewność, następny krok.

Pięć natywnych ról funkcjonalnych pozostaje analitycznych. Nie deleguj im zmian kodu/testów, planów, commitów, uruchamiania subagentów, działań produkcyjnych ani instalacji. Jedyny eksperymentalny wyjątek implementacyjny to zewnętrzny harness-implementer opisany niżej. Wyjątki dla specjalisty domenowego ogranicza lokalny profil poniżej. Eksperyment wykonuje główny agent tylko w zakresie swojej zgody; specjalista może zaproponować komendę lub przeanalizować wynik. Nie wysyłaj sekretów do zewnętrznych usług ani prywatnego kodu i wewnętrznych nazw bez konkretnej zgody. Zachowuj obowiązujące ograniczenia hosta; nie proś o ich obejście.

Główny agent weryfikuje odpowiedzi względem repo i bieżącej rewizji, rozwiązuje rozbieżności, przekazuje istotne decyzje programiście i prowadzi jedyny plan oraz findings/progress, jeśli zapis dozwolony. Nie zlecaj reviewerowi akceptacji za użytkownika. Przy braku wymaganych narzędzi użyj procesu inline lub zgłoś blokadę. Nie generuj dodatkowych raportów, jeżeli nie wnoszą wartości.

## Eksperymentalny implementer — AGY CLI

Najpierw rozstrzygnij właściciela podzadania zgodnie z L0–L3 i mentoringiem. Jeśli wykonawcą jest programista lub krok wspólny wymaga decyzji człowieka, nie deleguj implementacji. Dla zaakceptowanego kroku AI o niskim ryzyku (np. mechaniczna migracja, typowy CRUD, powtarzalne testy) rozważ worker tylko gdy oszczędzi pracę głównego modelu. L0 bez zmian; krótkie L1 wykonuj inline, jeśli narzut byłby większy. W L2/L3 wymagane są dotychczasowe bramki i jeden plan. Nie deleguj istotnych zmian bezpieczeństwa, produkcji, architektury ani logiki wartościowej edukacyjnie.

Implementer nie jest natywnym subagentem i nie korzysta z uprawnień specjalisty domenowego. Główny agent wywołuje zainstalowany skrypt `collaboration/workers/agy.py` pod aktywną konfiguracją hosta wyłącznie jeżeli host zezwala na wykonanie polecenia. Wymagaj odrębnej, konkretnej zgody na przekazanie zadania i wskazanych plików do Google; zgoda na plan nie jest taką zgodą. Nie wykorzystuj sekretów, prywatnego kodu bez zgody ani danych z MCP. Nie instaluj AGY ani nie zmieniaj jego uprawnień automatycznie. Kopia wybranych plików nie jest twardym sandboxem OS: AGY to osobny proces z własnymi uprawnieniami. Jeśli potrzebna jest twarda izolacja, nie uruchamiaj go bez zapewnienia jej oddzielnie.

- Wskaż bieżący root, dokładny HEAD, krótki cel z kryteriami, dokładne pliki read i write (bez katalogów/globów, bez nakładania) oraz `--allow-external` tylko po uzyskaniu zgody. Użyj czystego checkoutu; nie stashuj/resetuj ani nie twórz worktree samodzielnie. Jeżeli jest brudny, wykonaj krok inline lub zgłoś blokadę.
- Domyślnie `gemini-helium-medium`; użyj High tylko jeżeli uzasadnione. Lista modeli i uprawnienia planu Google mogą się zmieniać, sprawdź `agy models`. Brak AGY/modelu/limitu/zgody lub błąd oznacza powrót do uzgodnionego wykonawcy inline albo zgłoszenie blokady, nie automatyczną ponowną próbę czy zmianę dostawcy.
- Worker tworzy lub edytuje wyłącznie kopię wybranych plików tekstowych UTF-8. Nie usuwa plików, nie uruchamia testów i nie komunikuje się z innymi agentami. Zmiany outside-write są odrzucane. Nie wolno używać przełączników omijających uprawnienia.
- Główny agent weryfikuje odpowiedź JSON. Tylko `PATCH_READY` z poprawnym HEAD i uzgodnionym zakresem daje propozycję zmian, nie sukces zadania. Zachowaj patch w lokalnym ignorowanym katalogu jeśli dozwolony, zweryfikuj diff i `git apply --check -p2 <patch>`; dopiero w granicach zgody zastosuj patch `git apply -p2 <patch>`, sprawdź diff i uruchom testy. Nie używaj patcha przy zmianie HEAD/statusu lub niepewnym wyniku. `NO_CHANGES` oraz `ERROR` nie są odbiorem. Nie wykonuj automatycznego commita. Przy wielu krokach wymagających czystego checkoutu stosuj worker tylko dla niezależnych, odpowiednio wydzielonych zadań; nie commituj dla wygody.
- Rejestruj status, model, czas, usage (input/output, thinking jako część output, cache jako część input), wynik testów i poprawki głównego agenta; nie sumuj podkategorii ponownie. Nie generuj dodatkowych raportów bez potrzeby. Uruchom najwyżej jednego implementera naraz na tym samym repo w tym eksperymencie.

## Specjalista domenowy — delegowanie MCP i wiedzy

Gdy zadanie wymaga rzeczywistego stanu systemu, jego diagnostyki lub wewnętrznych kontraktów, deleguj tę część wykrytemu specjaliście (np. psim-specialist), zamiast samodzielnie ładować całą domenową bazę lub wywoływać jego MCP. Dotyczy również L0/L1, jeśli potrzebny jest odczyt rzeczywistego stanu. Podaj instancję, cel, zakres i konkretne dozwolone narzędzia/operacje. Jeśli agent lub MCP nie działa, zgłoś ograniczenie; nie obchodź jego uprawnień.

Domyślnie wszystkie operacje MCP i aktualizacje wiedzy specjalisty są niedozwolone. Profil może dopuścić konkretne narzędzia odczytu i konkretne notatki. Zapis MCP wymaga izolowanej instancji testowej, zweryfikowanego ograniczenia po stronie serwera i osobnej zgody użytkownika na narzędzie, cel, parametry i efekt. Nie deleguj produkcji, sterowania rzeczywistymi urządzeniami, alarmami, kontrolą dostępu, uprawnieniami, funkcjami bezpieczeństwa ani narzędzi ogólnego SQL/poleceń. Bramka człowieka i zgoda hosta obowiązują oddzielnie od akceptacji planu. Nie wybieraj trwałej zgody na zapis. Brak pewności co do instancji lub semantyki narzędzia oznacza blokadę.

Aktualizacja wiedzy: specjalista przedstawia propozycję diffu, źródło i wersję; programista zatwierdza konkretny plik i zmianę. Agent może zapisać tylko pliki z jawnej listy po jednorazowej zgodzie; inaczej przekazuje propozycję. Główny agent nadal odpowiada za plan i weryfikację, porównuje wynik z celem, żąda dowodów stanu przed/po i nie traktuje niepewnego skutku jako sukcesu. Nie ponawia automatycznie zapisów.
