# Polityka odczytu — v2.2.2

Najpierw bieżący projekt, potem potrzebne referencje z jawnie wskazanych katalogów; pozostałe katalogi wymagają zgody (ask) lub są niedostępne (deny). Zapis, Git, shell, MCP oraz przydział L0–L3 nie otrzymują nowych uprawnień. Profil nie jest sandboxem systemowym ani zgodą na przekazywanie kodu poza zatwierdzone środowisko.

Skopiuj examples/read-profile.json do lokalnej ścieżki poza publicznym repo, np. C:/workspace/resources/harness-read-profile.json. Dostosuj listę do faktycznie istniejących katalogów. Nie ma domyślnego allow dla całego workspace. Ścieżki muszą być bezwzględne, istniejące, bez wildcardów; cały dysk i katalog domowy są odrzucane. Używaj najmniejszego potrzebnego zakresu. Nie dodawaj katalogów sekretów.

```powershell
$read = "C:/workspace/resources/harness-read-profile.json"
py -3 setup.py install --opencode --replace --read-profile $read
py -3 setup.py verify --opencode --read-profile $read
```

Jeśli brakuje .sources, najpierw prepare i przegląd. Zrestartuj klienta. Globalna instalacja zapisuje znormalizowany profil w collaboration/read-access.json oraz generuje pięć definicji agentów. Podaj ten sam profil przy verify i kolejnej aktualizacji; pominięcie flagi przy install świadomie przywraca domyślny pusty profil z external_read=ask. Backup działa jak dotychczas.

Specjalista projektowy: dodaj read_paths i external_read do lokalnego domain-profile.json albo przekaż ten sam --read-profile jako wartości domyślne. Pola jawnie podane w profilu domenowym zastępują odpowiednie pola wspólnego profilu odczytu (nie sumujemy automatycznie list). Bez flagi nie dziedziczy listy globalnej. Zachowuje własną wspólną bazę oraz uprawnienia MCP.

```powershell
py -3 setup.py install --opencode --project C:/workspace/projects/psim --specialist psim-specialist --domain-profile C:/workspace/resources/psim-knowledge/profile.json --read-profile $read --update-specialist
py -3 setup.py verify --opencode --project C:/workspace/projects/psim --specialist psim-specialist --domain-profile C:/workspace/resources/psim-knowledge/profile.json --read-profile $read
```

PowerShell wrapper: -ReadProfile. OpenCode V1: użyj --opencode-v1 przy install i verify, jeśli potrzebujesz starszego formatu. Obie wersje generują ordered allow dla zewnętrznych katalogów po regule ask/deny oraz ograniczenia read dla typowych plików kluczy i .env. Agenci funkcjonalni są nadal read-only, mają read/grep/glob/skill; Researcher również publiczny web. Specjalista zachowuje jedynie jawne wyjątki domenowe. Codex i Claude dostają instrukcje odczytu, lecz uprawnienia systemowe i dostęp poza sandbox zależą od ustawień hosta. Primary agent czyta znormalizowany profil jako instrukcję; instalator nie modyfikuje natywnej polityki primary ani opencode.json.

Ograniczenia: reguły external_directory/read nie są izolacją OS; grep, glob, dowiązania, pluginy i istniejące zgody mogą mieć odmienne zachowanie, dlatego blokada typowych nazw sekretów jest dodatkową ochroną, nie gwarancją DLP. Nie przeszukuj sekretów nawet przez grep. Nie używaj stałych zgód na nieznane katalogi. Odczyt nie oznacza prawa do edycji ani wysyłania treści do zewnętrznych usług. Reguły hosta i firmy mają pierwszeństwo.

Test akceptacyjny: w testowym projekcie poproś Explorer i specjalistę o odczyt nieszkodliwego pliku z read_paths; sprawdź odczyt innego katalogu (ask/deny), odmowę edycji i shella, brak nowych praw MCP. Użyj sztucznego pliku .env bez prawdziwych sekretów do sprawdzenia odmowy read. Zweryfikuj zachowanie obu formatów klienta przed zastosowaniem do prywatnego kodu.

Testy offline: py -3 -m unittest -v test_setup test_agent_setup test_domain_profiles test_read_access. Dokumentacja: https://opencode.ai/docs/permissions/ i https://opencode.ai/docs/migrate-v1/.
