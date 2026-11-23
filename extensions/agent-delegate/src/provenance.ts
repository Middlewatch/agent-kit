import { createHash } from "node:crypto";

export interface ProvenanceEntry {
  tool: string;
  target: string;
  status: "ok" | "error";
  truncated: boolean;
  sha256: string;
}

export const MAX_PROVENANCE_ENTRIES = 64;
export const MAX_PROVENANCE_BYTES = 64 * 1024;
const MAX_TARGET_CHARS = 512;

function normalizePath(value: string): string {
  return value.replace(/^@/, "").replace(/^\.\//, "").replaceAll("\\", "/").slice(0, MAX_TARGET_CHARS);
}

function normalizeUrl(value: string): string | undefined {
  try {
    const url = new URL(value.replace(/[),.;]+$/, ""));
    url.hash = "";
    return url.toString().slice(0, MAX_TARGET_CHARS);
  } catch {
    return undefined;
  }
}

/** Build one bounded ledger entry from a completed child tool call. */
export function provenanceFromToolResult(event: {
  toolName: string;
  input: Record<string, unknown>;
  content: unknown;
  details?: Record<string, unknown>;
  isError?: boolean;
}): ProvenanceEntry {
  const text = Array.isArray(event.content)
    ? event.content.map((part) => typeof (part as { text?: unknown }).text === "string" ? (part as { text: string }).text : "").join("\n")
    : "";
  const details = event.details ?? {};
  const inputTarget = typeof event.input.path === "string" ? normalizePath(event.input.path)
    : typeof event.input.url === "string" ? normalizeUrl(event.input.url) ?? event.input.url
    : typeof event.input.query === "string" ? event.input.query
    : ".";
  const target = typeof details.finalUrl === "string" ? normalizeUrl(details.finalUrl) ?? details.finalUrl : inputTarget;
  return {
    tool: event.toolName,
    target,
    status: event.isError ? "error" : "ok",
    truncated: details.truncated === true || /\[(?:inspection output )?truncated/i.test(text),
    sha256: createHash("sha256").update(text).digest("hex"),
  };
}
