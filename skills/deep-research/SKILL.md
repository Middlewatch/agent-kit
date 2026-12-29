---
name: deep-research
disable-model-invocation: true
description: "Web research whose answer persists as a cited wiki report, with independent research and refutation passes. Use when the owner asks for research or a report. Not for a quick lookup."
---

# Deep research (two modes)

Every run produces one cited report per `references/report-spec.md`, filed into
`~/agent-kit/wiki`, with sources appended to the lane's link-map. You are the
orchestrator in both modes and the sole writer of the final report.

## Pick the mode

- **research (default):** orchestrator-led search, assisted by subagents only
  when a topic spans distinct extra domains. Use for factual comparisons or
  questions settled with 5 to 15 sources.
- **deep:** parallel subagent fan-out per sub-question followed by independent
  fresh-context refutation per load-bearing claim. Use when asked for deep or
  comprehensive research, when evidence must span multiple source types
  (papers, vendor docs, practitioner reports), or when the topic decomposes
  into 4+ independent angles.

Explicit user wording wins. Start in research mode when unsure and escalate to
deep mode if scoping widens.

## 0. Scope (both modes)

Restate the question as a verifiable goal. Ask clarifying questions first only
when missing constraints (budget, timeframe, region, use-case, or success
criteria) would steer the search in the wrong direction.

## Delegation across harnesses

Use whatever subagent tool the active harness provides:

- **Antigravity CLI:** `invoke_subagent` (or `run_workflow` for large parallel
  fan-outs) with clear read-only researcher or refuter prompts.
- **Pi:** `delegate` (`agent: "researcher"` with `references/findings.schema.json`,
  `agent: "refuter"` with `references/verdict.schema.json`).
- **Fallback (no subagent tool):** run the passes sequentially, writing raw
  findings to the scratchpad before starting the refutation pass so evidence
  collection stays separated from verification.

Issue independent subagent calls concurrently in one turn. Require each child
to return structured findings matching `references/findings.schema.json`
(researcher) or `references/verdict.schema.json` (refuter). When a child's
output is malformed or missing source URLs, re-run once with a sharper brief;
if it still fails, carry that angle or claim marked **[unverified]** rather
than inventing evidence.

## Research mode (default)

1. **Sketch 2 to 4 angles** that jointly settle the question, including a
   counter-case angle whenever hype or controversy applies.
2. **Search, fetch, extract.** Run varied queries, read promising primary
   sources, save compact notes (claim, URL, date, short quote) to the
   scratchpad, and move on so raw pages do not bloat context.
3. **Delegate extra domains** if the topic crosses distinct specialties.
4. **Verify load-bearing claims** with an independent fresh-context refuter
   pass that actively searches for counter-evidence. Mark unconfirmed claims
   **[unverified]**.
5. **Finish** per Shared finish below.

## Deep mode

1. **Decompose** into independently researchable sub-questions: 4 to 6 for
   standard breadth, 8 to 12 for exhaustive breadth. Include at least one angle
   targeting measured or academic evidence and one targeting practitioner
   criticism or failure modes.
2. **Phase A (research fan-out):** launch all researchers concurrently. Read
   returned findings and note gaps.
3. **Phase B (select load-bearing claims):** in root context, pick the claims
   where being wrong would reverse the conclusion (cap: 6 standard, 10
   exhaustive). Prioritize surprising, single-sourced, or decision-driving
   claims.
4. **Phase C (verify fan-out):** launch one fresh-context refuter per selected
   claim (up to 3 per claim at exhaustive breadth, majority rules).
5. **Phase D (synthesize):** write the report yourself per
   `references/report-spec.md`: answer up front, themes over sources, inline
   `[n]` citations pointing only to sources actually read. Present refuted
   claims as contested with counter-evidence and mark unconfirmed claims
   **[unverified]**. Label inference clearly.

## Shared finish

1. **Citation lint:** run
   `python3 ~/agent-kit/skills/deep-research/bin/citation-lint.py <report.md>`
   and fix every failure until exit 0.
2. **Prose check:** run `slopcheck -w <report.md>` if on PATH and fix
   convention flags.
3. **File to the wiki** per `references/report-spec.md`. Check for an existing
   note on the topic first and update it in place rather than creating a
   duplicate; report any new lane created.
4. **Update sources ledger:** append the run's sources to
   `~/agent-kit/wiki/<lane>/link-maps/<domain>.md`.
5. **Report run stats:** mode, breadth, subagents launched, verification
   outcomes, and the filed path.
