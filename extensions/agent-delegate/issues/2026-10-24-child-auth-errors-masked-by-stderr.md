# Open: failed child diagnostics surface stderr warnings instead of model errorMessage

**Filed:** 2026-10-24 (triaged from inbox on 2026-12-29).

**Status:** Open, deferred to the Pi extension review session.

## What happens

When a delegated child runs with `--no-extensions`, pi prints harmless stderr
warnings (`Warning: No models match pattern ...`) for any `enabledModels` entry
in `~/agent-kit/pi/settings.json` provided by an extension.

If the child fails before producing final text (for example an expired OAuth
refresh token returning `401` inside `message_end` with `stopReason: "error"`
and an `errorMessage`), `index.ts` falls back to `stderrText().slice(0, 1000)`
for `details.diagnostic` and drops `errorMessage`. That makes an auth or
provider error look like a model-routing failure.

## Candidate fix

Capture the assistant `errorMessage` from `message_end` whenever `stopReason`
is `"error"` and prefer it over raw stderr in `details.diagnostic`.
