# Context7 — instalacja MCP (osobny krok)

Wybierz po jednym sposobie na klienta, nie dubluj serwera. Context7 jest usługą zewnętrzną. Używaj zapytań dotyczących publicznego API; nie przekazuj kodu, danych ani sekretów projektu.

## Codex
W sesji PowerShell (w tym samym profilu CODEX_HOME co instrukcje):

```powershell
codex mcp list
codex mcp add context7 --url https://mcp.context7.com/mcp/oauth
codex mcp login context7
codex mcp list
```

Jeżeli serwer już istnieje, nie dodawaj go ponownie. OAuth może wymagać przeglądarki. Alternatywa: oficjalny plugin Context7 lub ręczna konfiguracja z API key zgodnie z dokumentacją; nie zapisuj klucza w repo.

## Claude Code
W terminalu (zakres użytkownika):

```powershell
claude mcp list
claude mcp add --transport http --scope user context7 https://mcp.context7.com/mcp/oauth
```

Uruchom Claude Code, `/mcp`, uwierzytelnij serwer jeżeli jest wymagane. Alternatywnie użyj oficjalnego pluginu Context7. Sprawdź aktualną dokumentację w razie różnic wersji.

- https://github.com/upstash/context7/blob/master/docs/clients/codex.mdx
- https://github.com/upstash/context7/blob/master/docs/clients/claude-code.mdx

Test: zapytaj o konkretną metodę publicznej biblioteki i wersję, polecając użycie Context7. Sprawdź, czy faktycznie wywołał resolve-library-id i query-docs (lub aktualne odpowiedniki).

## OpenCode

Opcjonalnie skonfiguruj Context7 osobno w OpenCode zgodnie z https://opencode.ai/docs/mcp-servers/ i https://github.com/upstash/context7. Nie nadpisuj istniejącego opencode.json ani nie zapisuj klucza w repo. Instalator kitu nie konfiguruje MCP.
