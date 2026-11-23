/**
 * Imported before ../index.ts: routes every tier through two stub slugs so
 * the suite exercises candidate order without following tiers.json, which
 * changes whenever the owner's routing does. The first candidate's provider
 * has an extension named for it; the second's does not.
 */
import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

export const FIRST_ROUTE = "stub/first";
export const SECOND_ROUTE = "plain/second";

const models = [FIRST_ROUTE, SECOND_ROUTE];
const dir = mkdtempSync(join(tmpdir(), "agent-delegate-tiers-"));
export const STUB_PROVIDER_EXTENSION = join(dir, "stub-provider");
mkdirSync(STUB_PROVIDER_EXTENSION);
const path = join(dir, "tiers.json");
writeFileSync(path, JSON.stringify({
  extensions: { stub: STUB_PROVIDER_EXTENSION },
  scout: { models, thinking: "low" },
  analyst: { models, thinking: "low" },
  judge: { models, thinking: "xhigh" },
}));
process.env.AGENT_DELEGATE_TIERS_FILE = path;
