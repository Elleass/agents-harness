# Planowanie adaptacyjne L0–L3

Kanoniczne granice uprawnień: globalny AGENTS.md / CLAUDE.md. Ten moduł nie przyznaje nowych uprawnień.

## Poziomy i Discovery
- L0: odpowiedź, bez plików stanu i planu; w razie potrzeby odczyt kontekstu.
- L1: krótki zakres i kryterium, realizacja oraz weryfikacja; bez osobnej ceremonii akceptacji, gdy zmiana została już zlecona. Przy ryzyku lub niejasnym zakresie podnieś poziom albo zatrzymaj się.
- L2: jeden plan funkcjonalności lub zadania wieloetapowego; zależności, kryteria odbioru i właściciele kroków.
- L3: jak L2 oraz analiza istotnych wariantów, konsekwencji, ryzyk, strategii testów i odwrócenia zmian (jeśli ma zastosowanie). Nie wymuszaj dodatkowych zgód dla odwracalnych detali.
- Discovery wykonuj tylko, gdy brakuje wiedzy potrzebnej do decyzji lub planu. Odczyt kodu, kontraktów i dokumentacji, diagnoza hipotez, bez zmian kodu. Zaproponuj bezpieczne eksperymenty w granicach zgody. Zgłoś istotne nierozstrzygnięte pytania; nie pozoruj pewności. Gdy analiza jest celem samym w sobie, nie wymuszaj planu implementacji.

## Jeden plan dla L2/L3
1. Zbadaj zadanie i zaproponuj powierzchowny workflow: stabilne ID kroków, cel, kryterium odbioru, zależności/blokady, wykonawca i kolejność. Szczegóły implementacji dopiero wtedy, gdy są potrzebne. Użyj `task-allocation.md`.
2. Zaproponuj plan w zwięzłej tabeli. Domyślnie profil Zrównoważony; nie wymagaj porównywania trzech profili, punktowania kroków ani estymacji czasu. Istotne ryzyka i nierozstrzygnięte decyzje wyróżnij. Zdefiniuj dodatkowe bramki L3 wyłącznie tam, gdzie konieczna jest decyzja człowieka.
3. Poproś o jedną akceptację planu przed zmianami kodu L2/L3; zapisz zakres, właścicieli, bramki i zgodę. Polecenie analizy nie jest akceptacją implementacji. Jeżeli użytkownik już jawnie zaakceptował ten konkretny plan, nie pytaj ponownie.
4. Realizuj zaakceptowane kroki agenta według zależności; odwracalne decyzje w zakresie podejmuj samodzielnie, weryfikuj wyniki, aktualizuj plan i postęp. Nie czekaj na zgodę między dwoma zaakceptowanymi krokami agenta, o ile nie ma bramki lub nowych okoliczności. Nie wykonuj kroku przypisanego programiście. Przy przekazaniu podaj kontrakt, kryteria i wskazówki; kontynuuj po informacji programisty, że jego krok jest gotowy, i weryfikacji zależności. Wspólny krok wymaga udziału programisty w ustaleniu decyzji lub rozwiązania; nie zastępuj go samodzielną implementacją.
5. Zatrzymaj się i poproś o zgodę, gdy zmienia się zakres, właściciel, istotna decyzja, ryzyko lub uzgodniona bramka; przy blokadzie zgłoś przyczynę i następny krok. Nie pytaj o kosmetyczną zmianę kolejności, jeśli nie wpływa na zobowiązania, zależności ani ryzyko. Zapisz zmianę i jej powód. Zakończenie planu nie upoważnia do commita, push, wdrożenia ani innych osobno chronionych operacji.

## Komunikacja
Podawaj krótko wynik, weryfikację, istotne blokady i następny krok. Bez automatycznych raportów po każdej drobnej czynności. Stan i historia w `WORKFLOW.md`. Po zakończeniu przedstaw wynik do odbioru; nie utożsamiaj wykonania z akceptacją użytkownika.
