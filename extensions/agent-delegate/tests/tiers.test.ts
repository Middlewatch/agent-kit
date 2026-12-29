import assert from "node:assert/strict";
import { resolve } from "node:path";
import test from "node:test";
import { THINKING_LEVELS, TIER_NAMES, loadProviderExtensions, loadTiers, parseProviderExtensions, parseTiers, resolveRoutes, usableRoutes } from "../src/tiers.ts";
import { resolveDelegateProfile } from "../src/profile.ts";

const TIERS = parseTiers(JSON.stringify({
  scout: { models: ["a/small", "b/small"], thinking: "low" },
  analyst: { models: ["a/mid"], thinking: "low" },
  judge: { models: ["a/deep", "b/deep"], thinking: "xhigh" },
}));

test("the shipped tiers.json parses and gives every tier a candidate", () => {
  assert.deepEqual(TIER_NAMES, ["scout", "analyst", "judge"]);
  assert.deepEqual(THINKING_LEVELS, ["low", "medium", "high", "xhigh"]);
  const shipped = loadTiers(resolve(import.meta.dirname, "..", "tiers.json"));
  for (const name of TIER_NAMES) assert.ok(shipped[name].models.length >= 1, `${name} has a candidate`);
  for (const path of Object.values(loadProviderExtensions(resolve(import.meta.dirname, "..", "tiers.json")))) {
    assert.match(path, /^~\/agent-kit\//, "a shipped extension path is written against the kit root");
  }
});

test("extensions maps provider ids to paths and is not mistaken for a tier", () => {
  const tier = { models: ["p/m"], thinking: "low" };
  const source = JSON.stringify({ extensions: { p: " ~/agent-kit/x " }, scout: tier, analyst: tier, judge: tier });
  assert.deepEqual(Object.keys(parseTiers(source)), ["scout", "analyst", "judge"]);
  assert.deepEqual(parseProviderExtensions(source), { p: "~/agent-kit/x" });
  assert.deepEqual(parseProviderExtensions(JSON.stringify({ scout: tier, analyst: tier, judge: tier })), {});
  assert.throws(() => parseProviderExtensions(JSON.stringify({ extensions: ["x"] })), /extensions must be an object/);
  assert.throws(() => parseProviderExtensions(JSON.stringify({ extensions: { p: "" } })), /extension for provider p needs a non-empty path/);
});

test("profiles default explore to scout, review and research to analyst", () => {
  assert.equal(resolveDelegateProfile("explore").tier, "scout");
  assert.equal(resolveDelegateProfile("review").tier, "analyst");
  assert.equal(resolveDelegateProfile("research").tier, "analyst");
});

test("a tier resolves to its candidates in order, each with the tier's thinking", () => {
  assert.deepEqual(resolveRoutes(TIERS, "scout", undefined, undefined), [
    { tier: "scout", model: "a/small", thinking: "low" },
    { tier: "scout", model: "b/small", thinking: "low" },
  ]);
  assert.deepEqual(resolveRoutes(TIERS, "analyst", undefined, undefined), [{ tier: "analyst", model: "a/mid", thinking: "low" }]);
});

test("a tier override replaces the profile default, and thinking overrides apply to every candidate", () => {
  assert.deepEqual(resolveRoutes(TIERS, "scout", "judge", undefined).map((route) => `${route.model} ${route.thinking}`), ["a/deep xhigh", "b/deep xhigh"]);
  assert.deepEqual(resolveRoutes(TIERS, "scout", "judge", "low").map((route) => `${route.model} ${route.thinking}`), ["a/deep low", "b/deep low"]);
  assert.deepEqual(resolveRoutes(TIERS, "analyst", undefined, "xhigh"), [{ tier: "analyst", model: "a/mid", thinking: "xhigh" }]);
});

test("usableRoutes keeps order and reports why each dropped candidate was dropped", () => {
  const routes = resolveRoutes(TIERS, "judge", undefined, undefined);
  assert.deepEqual(usableRoutes(routes, () => undefined), { usable: routes, skipped: [] });
  assert.deepEqual(usableRoutes(routes, (model) => (model === "a/deep" ? "no login or API key" : undefined)), {
    usable: [routes[1]],
    skipped: ["a/deep: no login or API key"],
  });
  assert.deepEqual(usableRoutes(routes, () => "gone").usable, []);
});

test("unknown tier and thinking params fail closed", () => {
  assert.throws(() => resolveRoutes(TIERS, "scout", "titan", undefined), /unsupported delegate tier: titan/);
  assert.throws(() => resolveRoutes(TIERS, "scout", 3 as unknown, undefined), /unsupported delegate tier: 3/);
  assert.throws(() => resolveRoutes(TIERS, "scout", undefined, "max"), /unsupported thinking level: max/);
});

test("malformed tier tables fail closed", () => {
  const ok = { models: ["p/m"], thinking: "low" };
  assert.throws(() => parseTiers("not json"), /tiers\.json: /);
  assert.throws(() => parseTiers("[]"), /tiers\.json: expected an object/);
  assert.throws(() => parseTiers(JSON.stringify({ scout: ok, analyst: ok })), /tiers\.json: missing tier judge/);
  assert.throws(() => parseTiers(JSON.stringify({ scout: ok, analyst: ok, judge: ok, oracle: ok })), /tiers\.json: unknown tier oracle/);
  const withBad = (tier: object) => JSON.stringify({ scout: ok, analyst: ok, judge: tier });
  assert.throws(() => parseTiers(withBad({ models: [], thinking: "high" })), /tiers\.json: tier judge needs a non-empty models array/);
  assert.throws(() => parseTiers(withBad({ model: "p/m", thinking: "high" })), /tiers\.json: tier judge has unknown key model/);
  assert.throws(() => parseTiers(withBad({ models: ["bare-id"], thinking: "high" })), /tiers\.json: tier judge has a model that is not provider\/id: bare-id/);
  assert.throws(() => parseTiers(withBad({ models: ["p/m"], thinking: "ultra" })), /tiers\.json: tier judge has invalid thinking: ultra/);
  assert.throws(() => parseTiers(withBad({ models: ["p/m"], thinking: "high", slug: "x" })), /tiers\.json: tier judge has unknown key slug/);
  assert.deepEqual(parseTiers(withBad({ models: ["p/m", "p/m", "q/m"], thinking: "high" })).judge.models, ["p/m", "q/m"], "a repeated candidate is listed once");
});
