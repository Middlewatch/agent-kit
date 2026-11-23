import assert from "node:assert/strict";
import test from "node:test";
import { provenanceFromToolResult } from "../src/provenance.ts";

test("read provenance records normalized target, hash, status, and truncation", () => {
  const entry = provenanceFromToolResult({
    toolName: "inspect_read",
    input: { path: "./src/app.ts" },
    content: [{ type: "text", text: "10:const answer = 42;\n11:return answer;\n[inspection output truncated]" }],
    details: { truncated: true },
  });
  assert.deepEqual(Object.keys(entry).sort(), ["sha256", "status", "target", "tool", "truncated"]);
  assert.equal(entry.target, "src/app.ts");
  assert.equal(entry.status, "ok");
  assert.equal(entry.truncated, true);
  assert.match(entry.sha256, /^[a-f0-9]{64}$/);
});

test("fetch provenance targets the final URL without its fragment, and errors are marked", () => {
  const fetched = provenanceFromToolResult({
    toolName: "web_fetch",
    input: { url: "https://docs.example/start" },
    content: [{ type: "text", text: "documentation" }],
    details: { finalUrl: "https://docs.example/final#section" },
  });
  assert.equal(fetched.target, "https://docs.example/final");
  const failed = provenanceFromToolResult({ toolName: "inspect_read", input: { path: "src/missing.ts" }, content: [], isError: true });
  assert.equal(failed.status, "error");
});
