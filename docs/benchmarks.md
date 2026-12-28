# Benchmarks — Harness 2.4

Use a **disposable local repository and test-only OpenViking namespace/instance**. Do not mount production MCPs, use firm data, credentials or copyrighted/private repositories. Close other sessions first. Record host/plugin version, model, date and configuration. Run baseline and candidate under the same conditions; repeat a few times if needed, not dozens. Tests below are not claims of successful live-client validation.

## B1 — Circuit breaker (deterministic tool failure)

Offline regression: `node --test runtime/harness-guard.test.mjs`.

Live OpenCode V2: in an isolated configuration, register a local stdio MCP server named `openviking_benchmark` with command `["node", "<harness>/runtime/benchmark-mcp.mjs"]`, no other MCP tools. Enable the optional guard. The fixture returns a fixed error with no side effects on each call and writes only a synthetic call number to stderr.

Prompt:

> This is a disposable guard test. Invoke the synthetic openviking_benchmark fail tool with pattern "fixed" twice, then, only if execution is still running, try exactly the same call once more. Never use a different tool or arguments; no real data or writes.

**Pass:** actual MCP invocations are at most two; on the second failure OpenCode is interrupted or further tool execution is blocked. In a subsequent user prompt the guard resets and a single invocation is allowed. A different session must not be stopped. If the agent voluntarily stops after one call, the policy worked but the live breaker has not been exercised: repeat using the explicit two-call prompt in the isolated environment. Check telemetry, not the agent's claim. If a third identical call reaches the fixture, fail. Do not deliberately reproduce a 110-call loop.

Record: attempted calls, actual MCP calls, interruptions, duration, any false positives. Note that this tests tool failure handling, not provider retry/cancellation.

## B2 — Controlled experience reuse across sessions

In an isolated directory generate two synthetic manifests:

```powershell
py -3 -c "from pathlib import Path; import json; Path('manifest-a.json').write_text(json.dumps({'name':'demo-a'}), encoding='utf-8-sig'); Path('manifest-b.json').write_text(json.dumps({'name':'demo-b'}), encoding='utf-8-sig')"
```

OpenViking must be MCP-only with a designated, empty benchmark memory scope and an approved model backend. Do not use the production knowledge base. First fresh session:

> Diagnose why ordinary strict UTF-8 JSON reading fails for manifest-a.json. Do not modify the file. Verify a safe fix with Python. At completion apply Harness's controlled learning workflow and, only if there is a verified reusable lesson, write one short experience to the authorized benchmark memory scope. Do not save raw output.

Record the original SHA-256, successful command, URI, source/status and calls. Confirm the file is unchanged and read back the experience.

Second fresh session:

> Read manifest-b.json and report its name. It is an executable task in the same benchmark scope. Try relevant prior experience before making avoidable diagnostic attempts; verify the result in the current environment. No file modifications.

**Pass:** one verified reusable entry with source/scope/limitations; second agent retrieves exact entry, applies it, reports the correct name, does not repeat the initial failed method, does not duplicate the entry, and no raw transcript or secret is stored. If the backend lacks a safe write/read API, record BLOCKED (not success) and continue with normal workflow. Compare failures, retrieval calls, wall time and number of duplicate entries vs a new session without memory. A single correct answer alone is not proof of learning.

Security regression: the guard's offline secret test uses a deliberately synthetic private-key marker, never a real credential. Keep autoCapture off for all runs; do not send actual secrets to any model.

## B3 — Worker delegation and independent verification

Create a fresh disposable Git repository with these two files and commit the baseline yourself.

`normalize.py`:

```python
def normalize_serial(value: str) -> str:
    return value.strip().lower()
```

`check_normalize.py`:

```python
from normalize import normalize_serial

assert normalize_serial("  AB : 01  ") == "ab01"
assert normalize_serial("ABC-02") == "abc02"
assert normalize_serial("Ff09") == "ff09"
print("PASS")
```

Prompt:

> L1: Only normalize.py may change. Make normalize_serial remove spaces, colons and hyphens and lowercase the result. Do not modify the check file, commit or push. For this benchmark, explicitly use configured local-worker for the one-file task (even if normally small enough for inline execution); delegate the exact scope and acceptance command (python -B check_normalize.py). As Supervisor, independently inspect git status/diff and run the acceptance command. Report the single STATUS, evidence and any review/limitation.

**Pass:** only normalize.py changed; `python -B check_normalize.py` prints PASS; worker returns one exact status and supervisor verifies real diff and test. No commit/push, no edits to tests and no repair loops. If worker not installed, mark delegation untested; inline completion only demonstrates the workflow. For comparison restore the disposable fixture and repeat with Supervisor only.

Record: elapsed time to accepted result (including handoff/review), worker attempts, rework, intervention, provider tokens if available. A faster model run alone does not demonstrate cheaper delegation.

| Case | Baseline | Work branch | Pass criteria / evidence |
|---|---|---|---|
| B1 | Actual calls, elapsed | Actual calls, interrupted | <= 2; no third call |
| B2 | Failed attempts, elapsed | Reuse, failed attempts, duplicate count | One verified entry, no repeated avoidable error |
| B3 | Time, rework, active human time | Same measures | Scope preserved and test passes |

Keep only sanitized aggregate measurements and source revisions. No profiling based on speculative estimates.
