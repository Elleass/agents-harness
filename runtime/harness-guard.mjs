// Optional OpenCode V2 runtime guard. Never persists tool input or output.
import { createHmac, randomBytes } from "node:crypto";

const LIMIT = 2;
const MAX_KEYS = 512;
const MAX_SESSIONS = 128;
const BLOCKED = "Harness guard: repeated tool failures; execution stopped. Inspect the error and use a new user turn after resolving the cause.";

function canonical(value) {
  return JSON.stringify(value ?? null, (_, v) => {
    if (v && typeof v === "object" && !Array.isArray(v)) {
      return Object.fromEntries(Object.keys(v).sort().map(k => [k, v[k]]));
    }
    return v;
  });
}

// Never retain the underlying arguments or error text. A per-process HMAC
// avoids publishing even a stable digest of potentially sensitive inputs.
function fingerprint(key, tool, input) {
  try {
    const body = canonical(input);
    return createHmac("sha256", key).update(tool).update("\0").update(body).digest("hex");
  } catch {
    return null;
  }
}

function isOvTool(tool, names) {
  return names.some(name => tool === "openviking_" + name ||
    tool === "openviking__" + name || tool === "mcp__openviking__" + name);
}

// Heuristic safety net, not DLP. This cannot inspect the content of a file/URL
// referenced by an import. Do not send sensitive data even when it passes.
export function containsSecretLikeText(value) {
  let text;
  try { text = JSON.stringify(value); } catch { return true; }
  if (typeof text !== "string") return false;
  return /-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----/.test(text) ||
    /\b(?:ghp_|github_pat_|sk-[A-Za-z0-9_-]{16,}|xox[baprs]-)[A-Za-z0-9_-]{8,}/.test(text) ||
    /\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b/.test(text) ||
    /\b(?:api[_-]?key|password|access[_-]?token|client[_-]?secret)\\?"?\s*[:=]\s*\\?["']?[A-Za-z0-9_+./=-]{12,}/i.test(text);
}

function textResult(result) {
  const values = [result?.output, result?.content];
  for (const value of values) {
    if (typeof value === "string" && value.trim()) return value.slice(0, 4096);
    if (Array.isArray(value)) {
      const first = value.find(v => v?.type === "text" && typeof v.text === "string");
      if (first) return first.text.slice(0, 4096);
    }
  }
  return "";
}

export function failure(event) {
  if (event.status === "error" || event.status === "failed") return true;
  if (event.status !== "completed") return false;
  const r = event.result;
  if (r?.isError === true || r?.metadata?.isError === true ||
      r?.metadata?.error === true) return true;
  const exit = r?.exitCode ?? r?.metadata?.exitCode ?? r?.metadata?.exit;
  if (typeof exit === "number" && exit !== 0) return true;
  // Some MCP adapters return an error envelope as successful text. Limit
  // recognition to OpenViking and unambiguous leading error envelopes.
  if (!/^(?:mcp__)?openviking_{1,2}/.test(event.tool || "")) return false;
  const text = textResult(r).trim();
  if (/^(?:Error:|MCP error\b|HTTP (?:4\d\d|5\d\d)\b|INVALID_URI\b|PERMISSION_DENIED\b)/i.test(text)) return true;
  if (text.startsWith("{")) {
    try {
      const obj = JSON.parse(text);
      if (obj?.isError === true || obj?.success === false || obj?.status === "error") return true;
    } catch { /* truncated / non-JSON result is not proof of failure */ }
  }
  return false;
}

export function createGuard({ interrupt, notify = () => {}, schedule = fn => setImmediate(fn), key = randomBytes(32) } = {}) {
  const sessions = new Map();
  let disposed = false;
  const sessionId = event => typeof event?.sessionID === "string" && event.sessionID ? event.sessionID : null;
  function state(id) {
    if (!sessions.has(id)) {
      // Under load, evict only an untripped session. Never release a stopped
      // session's blocker because another session exhausted the cache.
      if (sessions.size >= MAX_SESSIONS) {
        const oldestUntripped = [...sessions].find(([, candidate]) => !candidate.tripped);
        if (!oldestUntripped) return null;
        sessions.delete(oldestUntripped[0]);
      }
      sessions.set(id, { attempts: new Map(), tripped: false });
    }
    return sessions.get(id);
  }
  function stop(id, s) {
    if (s.tripped) return;
    s.tripped = true;
    notify("Harness guard: repeated identical tool failures. Requesting session interruption.");
    // Do not await interruption from inside an executing tool hook (the host
    // may wait for that hook to finish). Keep the breaker closed if it fails.
    schedule(() => {
      if (disposed || sessions.get(id) !== s || !s.tripped) return;
      Promise.resolve().then(() => interrupt?.({ sessionID: id, resume: false })).then(result => {
        if (result?.interrupted !== true) notify("Harness guard: interruption not confirmed; tool execution remains blocked for this turn.");
      }).catch(() => notify("Harness guard: interruption failed; tool execution remains blocked for this turn."));
    });
  }
  return {
    before(event) {
      if (disposed) return;
      if (isOvTool(event.tool, ["write", "edit", "remember", "add_resource", "add_skill"]) &&
          containsSecretLikeText(event.input)) {
        throw new Error("Harness guard: potential secret in OpenViking write/import arguments; do not retry with sensitive content.");
      }
      const id = sessionId(event);
      if (!id) return;
      if (sessions.get(id)?.tripped) throw new Error(BLOCKED);
    },
    after(event) {
      if (disposed) return;
      const id = sessionId(event);
      if (!id || typeof event.tool !== "string") return;
      const fp = fingerprint(key, event.tool, event.input);
      if (!fp) return;
      if (!failure(event)) {
        const previous = sessions.get(id);
        if (event.status === "completed" && previous && !previous.tripped) {
          previous.attempts.delete(fp);
          if (!previous.attempts.size) sessions.delete(id);
        }
        return;
      }
      const s = state(id);
      if (!s || s.tripped) return;
      if (!s.attempts.has(fp) && s.attempts.size >= MAX_KEYS) s.attempts.delete(s.attempts.keys().next().value);
      const count = (s.attempts.get(fp) ?? 0) + 1;
      s.attempts.set(fp, count);
      if (count >= LIMIT) stop(id, s);
    },
    reset(event) { const id = sessionId(event); if (id) sessions.delete(id); },
    dispose() { disposed = true; sessions.clear(); }
  };
}

export default {
  id: "agents-harness-guard",
  async setup(ctx) {
    if (typeof ctx?.tool?.hook !== "function" || typeof ctx?.session?.hook !== "function" ||
        typeof ctx?.session?.interrupt !== "function") {
      console.warn("Harness guard: compatible OpenCode V2 tool/session hooks and interrupt are required; inactive.");
      return;
    }
    const guard = createGuard({
      interrupt: args => ctx.session.interrupt(args),
      notify: message => console.warn(message)
    });
    await ctx.tool.hook("execute.before", event => guard.before(event));
    await ctx.tool.hook("execute.after", event => guard.after(event));
    await ctx.session.hook("prompt", event => guard.reset(event));
    // Keep sessions bounded; a new user prompt also resets its previous state.
    // Use the event stream for cleanup without retaining tool data.
    const controller = new AbortController();
    const events = typeof ctx.event?.subscribe === "function" ? (async () => {
      try {
        for await (const event of ctx.event.subscribe({ signal: controller.signal })) {
          if (event.type === "session.deleted") guard.reset({ sessionID: event.data?.sessionID ?? event.data?.sessionId });
        }
      } catch { /* cleanup is best effort; guard remains bounded */ }
    })() : Promise.resolve();
    return async () => { controller.abort(); guard.dispose(); await events.catch(() => {}); };
  }
};
