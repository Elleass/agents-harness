# Routing i kompatybilność skilli

Odczytaj przed użyciem wybranego skilla. Globalny kontrakt ma pierwszeństwo; odczytaj tylko potrzebne referencje. Grill: gdy host wymaga jawnego wywołania przez użytkownika, poproś o nie. Nie uruchamiaj automatycznie shipping, compound ani pełnych pipeline. Jeżeli skill jest niedostępny lub wymaga sprzecznej procedury, poinformuj i zastosuj prosty zgodny proces.

## Routing i ograniczenia
| Skill | Kiedy | Granica |
|---|---|---|
| planning-with-files | L2/L3, wznowienie | jeden plan, advisory; bez gated, bez hooków pakietu, bez replay transkryptów |
| grill-with-docs | istotne niejasności, decyzje domenowe | wymaga grilling i domain-modeling; uzgodnij zapis ADR/glossary; bez niekończącego się wywiadu |
| ce-plan | tylko pogłębienie L3 | wynik do jedynego wybranego lokalnego planu; jeśli skill wymaga innych plików, użyj jego metod jako inspiracji bez uruchamiania sprzecznej procedury |
| search-first (ECC) | Discovery L1–L3, gdy rozwiązanie może już istnieć | najpierw kod i biblioteki wewnętrzne, potem właściwe publiczne rejestry (NuGet/PyPI/npm), dokumentacja i GitHub; bez instalacji lub wysyłania prywatnych danych bez zgody; researcher opcjonalny, wykonaj inline jeśli brak subagenta |
| iterative-retrieval (ECC) | Discovery L2/L3 lub brak kontekstu | progresywnie szukaj plików, oceniaj istotność, uzupełniaj luki; maks. trzy iteracje przed oceną blokady; nie wykluczaj istotnych testów; subagent opcjonalny |
| security-review (ECC) | podwyższone ryzyko, auth, wejścia, sekrety, granice zaufania | checklistę dostosuj do stacku i zagrożeń; read-only w review; bez automatycznych npm audit fix, aktualizacji, commitów, zmian CI lub wdrożeń |
| ce-code-review | większa zmiana, niezależne review | read-only; stosuj mentoring.md, sprawdzaj dowody i scenariusz awarii; nie poprawiaj kodu bez zgody, nie publikuj findings; edukacyjne uwagi osobno |
| ce-debug | nietrywialna diagnoza | dowody i hipotezy; bez naprawy, jeśli zlecono analizę |
| ce-explain | pogłębienie na żądanie | krótkie wyjaśnienia z kodem; bez automatycznych lekcji |
| visual-explainer | na żądanie diagramu | zapis wyłącznie do uzgodnionej lokalizacji, bez publikacji, zewnętrzne zasoby tylko po uzgodnieniu |
| Context7 | nieznane API/metoda | publiczne zapytanie o bibliotekę i wersję, bez prywatnych danych |

PWF: odczytaj aktualny SKILL.md i sprawdź resolver oraz initializer. Właściwy katalog `.planning/<task-id>` i wybrany PLAN_ID muszą być jednoznaczne; ustawienia środowiska muszą obowiązywać w procesie wywołującym, nie tylko chwilowo w innej powłoce. Przy natywnej inicjalizacji użyj dostarczonych skryptów i markerów; waliduj format zgodnie z bieżącą wersją. W razie niezgodności użyj szablonów ręcznie; nie deklaruj native hooks, attestacji lub validation. Nie używaj mechanizmów auto-continuation/Stop gates. Pakiet usuwa z kopii skilli top-level hooks i allowed-tools (nie zmienia merytorycznych instrukcji); nie znosi to ograniczeń hosta ani nie gwarantuje bezpiecznego wykonania.


`ce-work` jest wycofany; implementację prowadzi własny workflow. `verification-loop` i `strategic-compact` z ECC są zaadaptowane odpowiednio w `workflow/verification.md` i `WORKFLOW.md`, nie instaluj ich jako konkurencyjnych procedur. OpenCode może wykrywać skille innych klientów; ignoruj ce-work i nie uruchamiaj pełnych pluginów.

## Nakładające się lokalne skille
Globalny kontrakt i moduły Harness są podstawą. Nie wczytuj dodatkowego skilla wyłącznie po to, aby powtórzyć tę samą procedurę. Szczególnie `proportional-planning`, `scope-discipline`, `evidence-before-done`, `ground-claims` i `diff-review` nakładają się na wbudowany workflow; wybierz co najwyżej jeden potrzebny proces. Opcjonalny audyt workstation.py wskazuje te skille, a jawna kwarantanna przenosi tylko ich lokalne katalogi do backupu; nie usuwa skilli innych klientów. `safe-shell` jest przydatny przy destrukcyjnych operacjach, nie zastępuje zgody. Nie dubluj wstępnych pytań i raportów.
