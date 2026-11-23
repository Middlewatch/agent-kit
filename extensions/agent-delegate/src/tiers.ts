/**
 * Model tiers: spend policy stays extension-owned. `tiers.json` beside the
 * extension maps each tier to an ordered list of `provider/id` candidates and
 * a default reasoning level. Dispatch takes the first candidate the session
 * can reach and falls through to the next when a child dies before doing any
 * work, so one missing login, spent subscription, or retired model does not
 * stop delegation. The root escalates routing by tier and thinking only; it
 * can never supply a slug, and a malformed table fails the extension at load.
 *
 * The optional `extensions` key maps a provider id to the pi extension that
 * registers it. Children run with --no-extensions, so a candidate on such a
 * provider is reachable only when its extension is named here and loaded
 * into the child.
 */

import { readFileSync } from "node:fs";

export const TIER_NAMES = ["scout", "analyst", "judge"] as const;
export type TierName = (typeof TIER_NAMES)[number];

const EXTENSIONS_KEY = "extensions";

export const THINKING_LEVELS = ["low", "medium", "high", "xhigh"] as const;
export type ThinkingLevel = (typeof THINKING_LEVELS)[number];

export interface TierRoute {
  /** Candidates in preference order, each `provider/id`. */
  models: string[];
  thinking: ThinkingLevel;
}

export type TierTable = Record<TierName, TierRoute>;

export interface ResolvedRoute {
  tier: TierName;
  model: string;
  thinking: ThinkingLevel;
}

/** Parse and validate a tier table, failing closed on any deviation. */
export function parseTiers(source: string): TierTable {
  let raw: unknown;
  try {
    raw = JSON.parse(source);
  } catch (error) {
    throw new Error(`tiers.json: ${error instanceof Error ? error.message : String(error)}`);
  }
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) throw new Error("tiers.json: expected an object of tiers");
  const table = raw as Record<string, unknown>;
  for (const key of Object.keys(table)) {
    if (key !== EXTENSIONS_KEY && !(TIER_NAMES as readonly string[]).includes(key)) throw new Error(`tiers.json: unknown tier ${key}`);
  }
  const result = {} as TierTable;
  for (const name of TIER_NAMES) {
    const entry = table[name];
    if (typeof entry !== "object" || entry === null || Array.isArray(entry)) throw new Error(`tiers.json: missing tier ${name}`);
    const route = entry as Record<string, unknown>;
    for (const key of Object.keys(route)) {
      if (key !== "models" && key !== "thinking") throw new Error(`tiers.json: tier ${name} has unknown key ${key}`);
    }
    if (!Array.isArray(route.models) || route.models.length === 0) {
      throw new Error(`tiers.json: tier ${name} needs a non-empty models array`);
    }
    const models: string[] = [];
    for (const model of route.models) {
      // A slash with text on both sides: dispatch splits provider from id here.
      if (typeof model !== "string" || !/^[^/\s]+\/\S+$/.test(model)) {
        throw new Error(`tiers.json: tier ${name} has a model that is not provider/id: ${String(model)}`);
      }
      if (!models.includes(model)) models.push(model);
    }
    if (typeof route.thinking !== "string" || !(THINKING_LEVELS as readonly string[]).includes(route.thinking)) {
      throw new Error(`tiers.json: tier ${name} has invalid thinking: ${String(route.thinking)}`);
    }
    result[name] = { models, thinking: route.thinking as ThinkingLevel };
  }
  return result;
}

export function loadTiers(path: string): TierTable {
  return parseTiers(readFileSync(path, "utf8"));
}

/** Provider id to extension path, as written; the caller expands `~/`. Call after parseTiers has accepted the source. */
export function parseProviderExtensions(source: string): Record<string, string> {
  const raw = (JSON.parse(source) as Record<string, unknown>)[EXTENSIONS_KEY];
  if (raw === undefined) return {};
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) throw new Error("tiers.json: extensions must be an object of provider id to extension path");
  const result: Record<string, string> = {};
  for (const [provider, path] of Object.entries(raw)) {
    if (typeof path !== "string" || path.trim() === "") throw new Error(`tiers.json: extension for provider ${provider} needs a non-empty path`);
    result[provider] = path.trim();
  }
  return result;
}

export function loadProviderExtensions(path: string): Record<string, string> {
  return parseProviderExtensions(readFileSync(path, "utf8"));
}

/**
 * Resolve one child's candidate routes in preference order: the profile's
 * default tier unless the call names another, the tier's thinking unless the
 * call names another. Both params fail closed on values outside the fixed
 * vocabularies.
 */
export function resolveRoutes(table: TierTable, defaultTier: TierName, tier: unknown, thinking: unknown): ResolvedRoute[] {
  const tierName = tier === undefined ? defaultTier : tier;
  if (typeof tierName !== "string" || !(TIER_NAMES as readonly string[]).includes(tierName)) {
    throw new Error(`unsupported delegate tier: ${String(tierName)}`);
  }
  const route = table[tierName as TierName];
  const level = thinking === undefined ? route.thinking : thinking;
  if (typeof level !== "string" || !(THINKING_LEVELS as readonly string[]).includes(level)) {
    throw new Error(`unsupported thinking level: ${String(level)}`);
  }
  return route.models.map((model) => ({ tier: tierName as TierName, model, thinking: level as ThinkingLevel }));
}

/**
 * Drop the candidates `unusable` gives a reason for, keeping the order.
 * `skipped` carries one `model: reason` line per dropped candidate.
 */
export function usableRoutes(
  routes: readonly ResolvedRoute[],
  unusable: (model: string) => string | undefined,
): { usable: ResolvedRoute[]; skipped: string[] } {
  const usable: ResolvedRoute[] = [];
  const skipped: string[] = [];
  for (const route of routes) {
    const reason = unusable(route.model);
    if (reason === undefined) usable.push(route);
    else skipped.push(`${route.model}: ${reason}`);
  }
  return { usable, skipped };
}
