# Workstation migration — Harness 2.4

This is an opt-in migration for OpenCode V2. The generic installer stays cross-host, and does not change MCP, models, existing native permissions or plugin configuration. Run only on a computer you administer and according to workplace policy. **Never copy an entire OpenCode/OpenViking home into Git or an external service.** Do not include private keys, tokens, auth files, configuration backups, hook state, databases or raw session exports. If credentials have been disclosed, rotate/revoke them with the operator; removing a file is not revocation. Independently review affected historical memory archives before any deletion. Harness cannot rotate credentials or erase previously captured secrets.

## 1. Synchronize portable rules

The main branch's domain profiles and the v2.3 optional OpenViking workflow are preserved; the portable worker contract has been separated from host/model configuration. Review installed instructions and local customization before update:

```powershell
py -3 setup.py prepare
py -3 setup.py install --opencode --replace --preserve-opencode-frontmatter
py -3 setup.py verify --opencode --preserve-opencode-frontmatter
```

For an existing prepared checkout, no new upstream download is needed if its sources are valid. Backups stay outside discovery. The preserve flag keeps the YAML header of existing managed agents rather than resetting their model/permissions; verify checks the body only in that mode, not the effective local permissions. Without that flag the normal installer renders the repository defaults. After reviewing the canonical body and your existing custom instructions, migrate an existing local-worker explicitly:

```powershell
py -3 workstation.py migrate-worker
```

This updates only the prompt body, backs up the old definition outside discovery, and **preserves its local model, mode, permissions and other YAML frontmatter byte-for-byte**. Review any local body customizations before replacing them. Never install a wildcard permission just to implement a workflow. The portable contract does not grant capabilities, and automated worker generation is intentionally not performed. Verify the actual runtime permissions independently. Review any local specialist definitions; keep domain profiles and project-specific notes unchanged.

## 2. Audit and set MCP-only mode

```powershell
py -3 workstation.py audit
py -3 workstation.py apply-mcp-only
py -3 workstation.py audit
```

Defaults use the OpenCode configuration directory and `~/.openviking`; override with `--opencode-root PATH` and `--ov-home PATH` if needed. The first command is read-only. The second explicitly merges only the six MCP-only switches (see `examples/openviking-mcp-only.json`) into local JSON and keeps all other keys, including connection settings. It creates a private backup beside the file; **that backup can contain credentials, must remain restricted to the operator and must not be exported**. Restart the client and verify the actual configuration: workspace/environment overrides can differ. This is not a comprehensive secure export or DLP tool. OpenViking's own sealing settings are not proof that tool results are redacted; keep auto-capture off. Even a loopback server and local embedding can use a remote VLM; only process work data on an explicitly approved backend and segregate personal and work knowledge.

## 3. Optional guard (OpenCode V2)

```powershell
py -3 workstation.py install-guard
```

This installs only `plugins/agents-harness-guard.js`, not a replacement for existing telemetry plugins. If the file differs it refuses unless `--replace` is supplied after review (backup). Restart the client. The plugin uses OpenCode V2 documented tool before/after, prompt and session interrupt APIs ([server plugin reference](https://opencode.ai/docs/build/plugins/server/)). It keeps an in-memory keyed fingerprint of identical tool inputs per session/turn; after two failures it requests interruption asynchronously and rejects further calls until the next user prompt. A successful retry clears the counter. Structured failures, nonzero structured exit codes and explicit leading OpenViking error envelopes are recognized; arbitrary textual errors may not be. Separate sessions are isolated. A bounded cache and process restarts limit historical detection. Model/provider retries outside tool hooks are not intercepted. If the host APIs are absent the guard is inactive. If interruption is not confirmed, it keeps blocking further tool calls; this cannot guarantee the model itself stops generating. No raw arguments, outputs or secret fingerprints are logged or stored. The separate heuristic blocks common secret-like values in direct OpenViking write/import arguments; false positives/negatives are possible and indirect file/URL contents are not scanned. It does not sandbox agents, grant/revoke permissions or verify remote data classification.

Roll back by closing OpenCode and moving only `agents-harness-guard.js` outside plugin discovery; restore any previous backup. Do not modify or remove the telemetry/OpenViking plugins. Real OpenCode V2 acceptance is required before enabling this in normal work. Offline tests mock the host.

## 4. Optional skill reduction

```powershell
py -3 workstation.py audit
py -3 workstation.py quarantine-overlap
```

The second command is an explicit opt-in move of five known overlapping local skill folders to a reversible timestamped backup outside discovery. It never removes other installed skills or modifies other clients' discovery roots. Review the list before running. Restore selected folders manually from the printed backup if needed. Keeping `safe-shell` and other useful specialist skills is intentional. Use a new client session to measure actual metadata/context change.

## Test and rollback

```powershell
py -3 -m unittest -q test_setup test_agent_setup test_domain_profiles test_workstation
node --test runtime/harness-guard.test.mjs
```

The tests use temporary directories, fake credentials, and mocked hooks; they do not contact a real OpenViking server or client. See [three isolated benchmarks](benchmarks.md) for runtime validation. For MCP-only rollback, close the client, inspect the private backup and restore the old settings only if this is a conscious choice; do not accidentally re-enable raw capture. Rotation, real memory cleanup and effective server permissions are separate operator actions.
