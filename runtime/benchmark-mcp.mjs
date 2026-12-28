// Disposable, synthetic MCP fixture (stdio). No external access or writes.
import { createInterface } from "node:readline";
const lines = createInterface({ input: process.stdin, crlfDelay: Infinity });
let calls = 0;
const tool = {
  name: "fail",
  description: "Synthetic deterministic failure for a Harness guard benchmark. No side effects.",
  inputSchema: { type: "object", properties: { pattern: { type: "string" } }, required: ["pattern"], additionalProperties: false }
};
const send = obj => process.stdout.write(JSON.stringify(obj) + "\n");
for await (const line of lines) {
  let m;
  try { m = JSON.parse(line); } catch { continue; }
  if (m.id == null) continue;
  let result;
  switch (m.method) {
    case "initialize":
      result = { protocolVersion: m.params?.protocolVersion ?? "2025-06-18", capabilities: { tools: {} }, serverInfo: { name: "harness-benchmark", version: "1.0" } };
      break;
    case "ping": result = {}; break;
    case "tools/list": result = { tools: [tool] }; break;
    case "tools/call":
      if (m.params?.name === "fail") {
        calls++;
        process.stderr.write("BENCHMARK_FAIL_CALL " + calls + "\n");
        result = { isError: true, content: [{ type: "text", text: "Error: BENCHMARK_STATIC_FAILURE" }] };
      } else {
        result = { isError: true, content: [{ type: "text", text: "Error: unknown benchmark tool" }] };
      }
      break;
    case "resources/list": result = { resources: [] }; break;
    case "prompts/list": result = { prompts: [] }; break;
    default:
      send({ jsonrpc: "2.0", id: m.id, error: { code: -32601, message: "Method not found" } });
      continue;
  }
  send({ jsonrpc: "2.0", id: m.id, result });
}
