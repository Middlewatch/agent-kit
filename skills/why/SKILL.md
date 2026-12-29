---
name: why
description: "Design rationale and history: why X works this way, why we picked Y, where a number came from, or dead code. Not for how a mechanism works today."
---

# Why

Reconstruct why code or a decision has its current shape from recorded evidence,
calibrated to what the record actually proves. "The record does not say" is a
valid and valuable answer.

Read `references/epistemics.md` before synthesizing.

## 1. Anchor

Identify the exact target (file paths, line ranges, key symbols, and recent
commits touching it). If the question is broad, state your best-guess anchor
and start; the owner will redirect if needed.

## 2. Sweep the record

Work through sources in order, recording what you searched and what came back
empty (null results are evidence):

1. **Source control:** `git log --follow`, `git log -S '<exact>'`, `git blame`,
   `git show`, and `gh` PR/issue history when a remote exists. Dependency
   rationale lives in the introducing commit per `vet-dependency`. See
   `references/code-archaeology.md` for search commands.
2. **Decision records and docs:** `docs/adr/`, specs, README, and inline design
   docs.
3. **Session journals:** search `~/agent-kit/journals` (via `memory_search` in
   Pi, `autojournal search <terms>`, or `rg`) for deliberation that never made
   it into git commits.
4. **Reference packs and wiki:** check relevant notes under `~/agent-kit/wiki`
   or `~/agent-kit/reference/coding-languages/` if the code looks defensive.
5. **Upstream:** for third-party behavior or pinned versions, check changelogs,
   issues, or release notes via web search.

Stop sweeping a source once it settles the question or goes cold. Escalate to
read-only subagents (`invoke_subagent` in Antigravity CLI, `delegate` in Pi)
only when the trail spans more files than fits comfortably in one context.

## 3. Synthesize and present

Test any hypothesis offered in the user's question against the record rather
than confirming it. Structure the reply:

- **Question and anchor:** 1 to 2 sentences naming the target files and symbols.
- **Direct and supported evidence:** `[Direct]` for explicit single-source
  citations; `[Supported]` when multiple cited items converge. Quote or point
  to exact commits, files, or journal episodes.
- **Reasonable inference (omit if none):** `[Inferred]` claims with explicit
  reasoning steps and hedged phrasing.
- **Competing hypotheses (omit if clear):** evidence for and against each story.
- **Gaps and sources consulted:** unanswered questions, empty searches, and
  unavailable sources.
- **Confidence summary:** 1 to 2 sentences calibrated per
  `references/epistemics.md`.

## 4. Close the loop

When an investigation uncovers durable rationale missing from the repo, offer
to record it as an ADR (via `adr`) or drop a candidate note in
`~/agent-kit/inbox`.

## Failure modes to avoid

- Treating code mechanics ("it checks for null") as intent without external
  evidence.
- Stopping at the most recent commit when the shape came from an earlier change.
- Presenting uncited stories as settled fact or omitting search gaps.
