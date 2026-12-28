# Przydzielanie odpowiedzialności

Poziom L0–L3 określa proces, a nie to, kto pisze kod. Przydzielaj właścicieli podzadaniom L2/L3; dla L1 wystarczy jawny zakres zgody i właściciel wynikający z polecenia.

## Kryteria
- **Wartość edukacyjna** (niska/wysoka/nieznana): czy samodzielna praca nad mechanizmem wnosi realną wiedzę? Nie myl nieznajomości składni/API z nieznajomością koncepcji. Uwzględnij to, co programista już umie; nie egzaminuj.
- **Ryzyko techniczne** (niskie/średnie/wysokie/nieznane): skutki błędów, zasięg, odwracalność, możliwość weryfikacji. Nieznane istotne ryzyko wymaga Discovery, nie automatycznego delegowania.
- **Znaczenie biznesowe**: oceniaj, jeśli wpływa na kolejność, zakres lub kryterium odbioru; wysokie znaczenie nie oznacza automatycznie wysokiego ryzyka technicznego.
- **Złożoność podzadania**: niska/średnia/wysoka tylko gdy wpływa na dekompozycję, zależności lub sposób realizacji. Bez skali 1–5 i bez sumowania punktów. Uzasadniaj tylko istotne oceny.

| Ryzyko | Wartość edukacyjna | Domyślny przydział |
|---|---|---|
| Niskie | Niska | Agent: implementacja i testy |
| Niskie | Wysoka | Programista: implementacja, agent: wskazówki i review |
| Wysokie | Niska | Wspólne uzgodnienie decyzji, agent może wykonać ograniczone, weryfikowalne kroki; człowiek zatwierdza istotne decyzje |
| Wysokie | Wysoka | Wspólne projektowanie, programista realizuje wartościowe mechanizmy, agent wspiera i weryfikuje |

Dla średniego ryzyka dobierz proporcjonalny nadzór; nieznaną wartość edukacyjną traktuj jako hipotezę i zapytaj tylko jeśli zmieni przydział. Macierz jest wskazówką, nie automatycznym algorytmem. Nie deleguj w ciemno krytycznych mechanizmów. Wspólnie projektuj istotną logikę biznesową i infrastrukturę. Można wykonać jedną reprezentatywną metodę samodzielnie, a powtarzalną resztę delegować po uzgodnieniu.

## Profile — opcjonalna korekta przydziału
- **Zrównoważony (domyślny)**: powyższa macierz, bez dodatkowego wyboru profilu.
- **Rozwój**: więcej samodzielnej pracy nad wartościowymi mechanizmami; bez ćwiczenia rutynowego boilerplate.
- **Produktywność**: więcej delegowania ograniczonych i weryfikowalnych kroków, bez znoszenia bramek bezpieczeństwa i akceptacji decyzji.
Porównaj profile tylko na żądanie lub gdy realny kompromis między czasem a nauką zmieni plan. Podaj różnice w odpowiedzialności i względnym koszcie; szacunki czasu łącznego i aktywnego czasu programisty tylko jeśli potrzebne i oparte na danych, z założeniami i niepewnością. Nie narzucaj zmiany profilu; zmiana właściciela zaakceptowanego kroku wymaga zgody.

## Wybór wykonawcy AI (opcjonalny Worker)
Wybór modelu następuje po przydziale odpowiedzialności. Nie deleguj wyłącznie dlatego, że model lokalny ma zerowy koszt API. Supervisor wykonuje krótkie, pilne i niejasne zadania sam; Worker pomaga przy czasochłonnym zbieraniu dowodów i rutynowym, jednoznacznym kroku z automatycznym testem. Nie deleguj krytycznych mechanizmów, produkcji ani kroków programisty. Jedna akcja/plik, jawne kryterium i limit operacyjny w zleceniu; jedna korekta z nowym kontekstem lub węższym zakresem, potem przejęcie albo blokada. Nie łącz niezależnych edycji ani nie kolejkuj wielu workerów dla samej równoległości. Oceniaj czas do zaakceptowanego wyniku, interwencje, rework i koszt review — nie czas aktywnej inferencji ani liczbę wywołań. Nie zwiększaj okna kontekstu lub poziomu rozumowania bez pomiaru na reprezentatywnych zadaniach.
