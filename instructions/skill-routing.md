# Routing i kompatybilność skilli

Odczytaj przed użyciem wybranego skilla. Globalny kontrakt ma pierwszeństwo; odczytaj tylko potrzebne referencje. Grill: gdy host wymaga jawnego wywołania przez użytkownika, poproś o nie. Nie uruchamiaj automatycznie shipping, compound ani pełnych pipeline. Jeżeli skill jest niedostępny lub wymaga sprzecznej procedury, poinformuj i zastosuj prosty zgodny proces.

## Routing i ograniczenia
| Skill | Kiedy | Granica |
|---|---|---|
| planning-with-files | L2/L3, wznowienie | jeden plan, advisory; bez gated, bez hooków pakietu, bez replay transkryptów |
| grill-with-docs | istotne niejasności, decyzje domenowe | wymaga grilling i domain-modeling; uzgodnij zapis ADR/glossary; bez niekończącego się wywiadu |
| ce-plan | pogłębienie L3 lub złożonego kroku | wynik do jedynego wybranego lokalnego planu; jeśli skill wymaga innych plików, użyj jego metod jako inspiracji bez uruchamiania sprzecznej procedury |
| ce-work | implementacja zaakceptowanego kroku agenta | standalone jest niezgodny; nawet return-to-caller może wymagać commitów. Sprawdź aktualne referencje. Jeżeli commit obowiązkowy przed zgodą, nie uruchamiaj; implementuj bez niego |
| ce-code-review | większa zmiana, niezależne review | read-only; nie poprawiaj kodu bez zgody, nie publikuj findings; edukacyjne uwagi osobno |
| ce-debug | nietrywialna diagnoza | dowody i hipotezy; bez naprawy, jeśli zlecono analizę |
| ce-explain | pogłębienie na żądanie | krótkie wyjaśnienia z kodem; bez automatycznych lekcji |
| visual-explainer | na żądanie diagramu | zapis wyłącznie do uzgodnionej lokalizacji, bez publikacji, zewnętrzne zasoby tylko po uzgodnieniu |
| Context7 | nieznane API/metoda | publiczne zapytanie o bibliotekę i wersję, bez prywatnych danych |

PWF: odczytaj aktualny SKILL.md i sprawdź resolver oraz initializer. Właściwy katalog `.planning/<task-id>` i wybrany PLAN_ID muszą być jednoznaczne; ustawienia środowiska muszą obowiązywać w procesie wywołującym, nie tylko chwilowo w innej powłoce. Przy natywnej inicjalizacji użyj dostarczonych skryptów i markerów; waliduj format zgodnie z bieżącą wersją. W razie niezgodności użyj szablonów ręcznie; nie deklaruj native hooks, attestacji lub validation. Nie używaj mechanizmów auto-continuation/Stop gates. Pakiet usuwa z kopii skilli top-level hooks i allowed-tools (nie zmienia merytorycznych instrukcji); nie znosi to ograniczeń hosta ani nie gwarantuje bezpiecznego wykonania.

