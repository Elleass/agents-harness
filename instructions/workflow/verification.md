# Weryfikacja i odbiór

- Agent domyślnie przygotowuje i wykonuje proporcjonalne lokalne testy w zakresie zgody; wspólne projektowanie testów tylko jeśli wnosi wartość edukacyjną. Zmiany w testach traktuj jako edycje objęte zakresem i przydziałem.
- Sprawdź wymagania, kontrakty, przypadki brzegowe i końcowy diff. L1: adekwatne sprawdzenie lokalnej zmiany. L2: kryteria kroków oraz integracja całości. L3: dodatkowo scenariusze ryzyka, regresje oraz możliwość wycofania, gdy dotyczy.
- Odróżnij review, build, test, CI, wdrożenie i weryfikację na urządzeniu. Nie deklaruj niewykonanych sprawdzeń. Jeśli nie można ich wykonać, wskaż ograniczenie i pozostałe ryzyko.
- Przy L2/L3 zapisuj dowody w istniejącym planie i progress. Oznacz wykonane kroki jako complete, jeśli kryterium wykonania spełniono; zapis zgody/odbioru prowadź oddzielnie. Gdy bramka wymaga akceptacji użytkownika, nie przechodź dalej przed jej uzyskaniem.
- Przed zakończeniem podaj wynik, wyniki sprawdzeń, istotne ograniczenia i następny krok. Nie commituj bez akceptacji wykonanego etapu; nie publikuj ani nie wykonuj innych chronionych operacji bez wymaganej osobnej zgody.

## Weryfikacja proporcjonalna (na podstawie ECC verification-loop)
Dla L2/L3 dobierz adekwatne sprawdzenia i wykonaj je w kolejności zależności: build, sprawdzanie typów, lint, testy, bezpieczeństwo, końcowy diff. Stosuj komendy udokumentowane w danym projekcie; nie narzucaj poleceń npm w .NET/C++/Python. Nie instaluj brakujących narzędzi ani nie uruchamiaj operacji sieciowych/produkcyjnych bez zgody. Dla L1 wystarczy adekwatne minimum. Przy każdym istotnym sprawdzeniu zapisz wynik (pass/fail/nie dotyczy/niewykonane i powód), naprawiaj wyłącznie w zatwierdzonym zakresie. Nie uznawaj braku narzędzia za zaliczenie; nie wymuszaj uniwersalnego progu coverage.

## Po istotnym zadaniu
Jeśli wystąpił nowy, udokumentowany i powtarzalny problem lub sprawdzona metoda przydatna w przyszłości, oceń jedno doświadczenie wg `collaboration/openviking-memory.md`. Utrwalaj wyłącznie zweryfikowane, bezpieczne ustalenia w zatwierdzonej przestrzeni. Przy braku OpenViking lub niepewnym dowodzie zostaw zwięzłe findings, jeśli plan istnieje. Nie uruchamiaj dodatkowej sesji tylko po to, aby pamięć zapełnić.
