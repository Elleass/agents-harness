import test from "node:test";
import assert from "node:assert/strict";
import plugin, { createGuard, failure, containsSecretLikeText } from "./harness-guard.mjs";

const event = (sessionID, input = { uri: "viking://demo", pattern: "test" }, status = "error") =>
  ({ sessionID, tool: "openviking_grep", input, status });

test("two same failures interrupt once and block future tool calls until a new prompt", async () => {
  const scheduled = [], calls = [], notices = [];
  const g = createGuard({ schedule: f => scheduled.push(f), notify: s => notices.push(s),
    interrupt: async args => { calls.push(args); return { interrupted: true }; } });
  g.before(event("a")); g.after(event("a"));
  g.before(event("a")); g.after(event("a", { pattern: "test", uri: "viking://demo" }));
  assert.throws(() => g.before(event("a")), /repeated tool failures/);
  assert.throws(() => g.before({ sessionID: "a", tool: "shell", input: {} }), /repeated tool failures/);
  g.after(event("a"));
  assert.equal(scheduled.length, 1);
  scheduled[0]();
  await new Promise(resolve => setImmediate(resolve));
  assert.deepEqual(calls, [{ sessionID: "a", resume: false }]);
  assert.ok(notices.every(s => !s.includes("viking://demo")));
  assert.doesNotThrow(() => g.before(event("b")));
  g.reset({ sessionID: "a" });
  assert.doesNotThrow(() => g.before(event("a")));
});

test("different inputs, sessions and successful retry do not trip", () => {
  const g = createGuard({ schedule: () => assert.fail("unexpected interrupt") });
  g.after(event("a"));
  g.after(event("b"));
  g.after(event("a", { pattern: "other" }));
  g.after(event("a", { uri: "viking://demo", pattern: "test" }, "completed"));
  g.after(event("a"));
  assert.doesNotThrow(() => g.before(event("a")));
});

test("provider-returned OpenViking error envelope and shell exit codes", () => {
  assert.ok(failure({ ...event("a", {}, "completed"), result: { content: [{ type: "text", text: "Error: invalid input" }] } }));
  assert.ok(failure({ ...event("a", {}, "completed"), result: { content: '{"status":"error"}' } }));
  assert.ok(failure({ sessionID: "a", tool: "shell", status: "completed", result: { metadata: { exitCode: 1 } } }));
  assert.equal(failure({ sessionID: "a", tool: "read", status: "completed", result: { content: "Error: example in source code" } }), false);
  assert.equal(failure({ ...event("a", {}, "completed"), result: { content: "Found matches" } }), false);
});

test("secret-shaped synthetic payload blocked on explicit OpenViking write, no raw value in error", () => {
  const g = createGuard();
  const synthetic = "-----BEGIN RSA PRIVATE KEY-----\nSYNTHETIC-DEMO-NOT-A-KEY\n-----END RSA PRIVATE KEY-----";
  assert.ok(containsSecretLikeText({ content: synthetic }));
  assert.throws(() => g.before({ sessionID: "a", tool: "openviking_write", input: { content: synthetic } }),
    error => /potential secret/.test(error.message) && !error.message.includes("SYNTHETIC"));
  assert.doesNotThrow(() => g.before({ sessionID: "a", tool: "read", input: { path: "README.md" } }));
  assert.doesNotThrow(() => g.before({ sessionID: "a", tool: "openviking_edit", input: { content: "PowerShell script verified" } }));
});

test("failed interruption keeps blocker; reset invalidates queued interrupt", async () => {
  const queued = [], notices = [];
  let interrupts = 0;
  const g = createGuard({ schedule: f => queued.push(f), notify: s => notices.push(s),
    interrupt: async () => { interrupts++; throw Error("not available"); } });
  g.after(event("a")); g.after(event("a"));
  queued.shift()();
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(interrupts, 1);
  assert.match(notices.at(-1), /interruption failed/);
  assert.throws(() => g.before(event("a")), /stopped/);
  g.reset({ sessionID: "a" });
  g.after(event("a")); g.after(event("a"));
  g.reset({ sessionID: "a" });
  queued.shift()();
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(interrupts, 1);
});

test("V2 hooks are wired and cleanup supported without a real client", async () => {
  const hooks = new Map();
  const ctx = { tool: { hook: async (name, cb) => hooks.set(name, cb) },
    session: { hook: async (name, cb) => hooks.set(name, cb), interrupt: async () => ({interrupted:true}) } };
  const clean = await plugin.setup(ctx);
  assert.deepEqual([...hooks.keys()], ["execute.before", "execute.after", "prompt"]);
  await clean();
});

test("synthetic MCP fixture has deterministic errors without leaking arguments", async () => {
  const { spawnSync } = await import("node:child_process");
  const fixture = new URL("./benchmark-mcp.mjs", import.meta.url);
  const { fileURLToPath } = await import("node:url");
  const messages = [
    { jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-06-18" } },
    { jsonrpc: "2.0", id: 2, method: "tools/list" },
    { jsonrpc: "2.0", id: 3, method: "tools/call", params: { name: "fail", arguments: { pattern: "synthetic input" } } },
    { jsonrpc: "2.0", id: 4, method: "tools/call", params: { name: "fail", arguments: { pattern: "synthetic input" } } }
  ];
  const run = spawnSync(process.execPath, [fileURLToPath(fixture)], {
    input: messages.map(m => JSON.stringify(m)).join("\n") + "\n", encoding: "utf8"
  });
  assert.equal(run.status, 0);
  const responses = run.stdout.trim().split("\n").map(line => JSON.parse(line));
  assert.equal(responses[1].result.tools[0].name, "fail");
  assert.ok(responses[2].result.isError);
  assert.deepEqual(responses[2].result, responses[3].result);
  assert.match(run.stderr, /BENCHMARK_FAIL_CALL 2/);
  assert.ok(!run.stderr.includes("synthetic input") && !run.stdout.includes("synthetic input"));
});
