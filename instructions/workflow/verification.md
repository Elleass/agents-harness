# Weryfikacja i odbiór

- Agent domyślnie przygotowuje i wykonuje proporcjonalne lokalne testy w zakresie zgody; wspólne projektowanie testów tylko jeśli wnosi wartość edukacyjną. Zmiany w testach traktuj jako edycje objęte zakresem i przydziałem.
- Sprawdź wymagania, kontrakty, przypadki brzegowe i końcowy diff. L1: adekwatne sprawdzenie lokalnej zmiany. L2: kryteria kroków oraz integracja całości. L3: dodatkowo scenariusze ryzyka, regresje oraz możliwość wycofania, gdy dotyczy.
- Odróżnij review, build, test, CI, wdrożenie i weryfikację na urządzeniu. Nie deklaruj niewykonanych sprawdzeń. Jeśli nie można ich wykonać, wskaż ograniczenie i pozostałe ryzyko.
- Przy L2/L3 zapisuj dowody w istniejącym planie i progress. Oznacz wykonane kroki jako complete, jeśli kryterium wykonania spełniono; zapis zgody/odbioru prowadź oddzielnie. Gdy bramka wymaga akceptacji użytkownika, nie przechodź dalej przed jej uzyskaniem.
- Przed zakończeniem podaj wynik, wyniki sprawdzeń, istotne ograniczenia i następny krok. Nie commituj bez akceptacji wykonanego etapu; nie publikuj ani nie wykonuj innych chronionych operacji bez wymaganej osobnej zgody.
