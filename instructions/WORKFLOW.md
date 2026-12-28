# Lokalny stan i wznowienie pracy

Odczytaj dla L2/L3. Kanoniczne uprawnienia: globalny AGENTS.md / CLAUDE.md; proces: `workflow/planning.md`. Jeden plan w `.planning/<task-id>/`, lokalny i niewersjonowany; nie twórz dodatkowych plików stanu w innym miejscu bez zgody.

## Pliki i stan
- `task_plan.md`: aktualny plan, początkowy szkic, kryteria, właściciele, zależności, uzasadnienia istotnych ocen i zgody. Zachowaj stabilne ID P1, P2...; nie zmieniaj ID po zmianie kolejności. Zastąpiony krok oznacz w historii. Dla PWF zachowaj `### Phase N: ...` i dokładnie jeden `**Status:** pending | in_progress | complete` (wybierz jedną wartość). Complete oznacza spełnione kryterium wykonania, nie automatyczną akceptację przez użytkownika. Osobno zapisuj bramkę (brak / oczekuje / zaakceptowana / blokada) i odbiór. Gdy obowiązują wcześniej zaakceptowane bramki, zachowaj ich semantykę i nie luzuj ich bez zgody.
- `findings.md`: istotne dowody, decyzje (warianty, powody, odrzucone opcje), ryzyka, wiedza, problemy poza zakresem. Linki do plików i rewizja, bez sekretów. Nie twórz profilu kompetencji.
- `progress.md`: append-only historia zmian planu (stary/nowy, powód, wpływ, akceptacja gdy wymagana), wykonania, testów i przekazań. Data, branch/HEAD, status, następny krok. Nie kopiuj pełnych logów.
- Jeden właściciel planu. Przy wielu aktywnych zadaniach poproś o ID, nigdy nie wybieraj przez mtime. Najpierw zweryfikuj wykluczenie `.planning/`: `git ls-files -- .planning` ma być puste; `git check-ignore -- .planning/<task-id>/task_plan.md` ma potwierdzić ignorowanie (sprawdź też findings i progress). Uwzględnij worktree i `git rev-parse --git-path info/exclude`. Nie zapisuj w śledzonym katalogu. Nie dodawaj go do indeksu nawet przy commitach. Szablony są w `collaboration/templates/`. Jeśli nie można zagwarantować wykluczenia albo użytkownik zakazał zapisów, prowadź plan w rozmowie i ujawnij ograniczenie wznowienia.

## Wznowienie
Odczytaj właściwy plan i postęp, porównaj branch/HEAD, diff i status. Krótko podaj etap, wykonawcę, blokady, istotne rozbieżności i następny krok. Kontynuuj wcześniej zaakceptowane kroki agenta, o ile nie ma rozbieżności, nowych ryzyk, granicy właściciela ani bramki. Nie przechodź przez bramkę bez zgody. Plany v1 pozostają ważne: nie przepisuj historii ani nie uznawaj akceptacji starego etapu za akceptację całego planu v2; zmianę procesu dla aktywnego zadania uzgodnij.

## Krótki checkpoint
- Wynik: ... (pliki tylko gdy przydatne)
- Weryfikacja: ... / niewykonane: ...
- Blokada/ryzyko: ... (pomiń jeśli brak)
- Następny krok: Pn, wykonawca ... — akceptujesz? (tylko gdy wymagana zgoda)

## Kompaktowanie kontekstu (na podstawie ECC strategic-compact)
Przed ręcznym kompaktowaniem lub przekazaniem sesji, najlepiej na logicznej granicy etapu, aktualizuj istniejące task_plan.md, findings.md i progress.md, jeśli ich zapis jest dozwolony. Zachowaj bieżący etap, właściciela, zgody, niepewności, dowody testów, istotne decyzje i następny krok. Nie twórz drugiej pamięci ani nie zapisuj transkryptów. Po kompaktowaniu zastosuj procedurę wznowienia i odczytaj każdy plik bezpośrednio przed pierwszą edycją; nie zmieniaj bramek. Bez hooków automatycznego compact.
