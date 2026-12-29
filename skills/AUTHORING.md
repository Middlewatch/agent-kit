# Authoring agent skills

## Core principle

Never let an LLM be the sole author of a skill. Draft the workflow from real
runs yourself, keep it tight, and do the final edit by hand. A skill earns its
slot in the global catalog only when it captures a recurring personal workflow,
domain constraint, or deterministic check that models will not apply on their
own.

## Where instructions live

- **Global guide (`guidance/AGENTS.md`):** short, universal rules loaded on
  every turn. Keep it lean.
- **Playbook (`guidance/TEACHING.md`):** policy shared across a family of
  skills, read only when those skills run.
- **`SKILL.md`:** trigger description, goal, boundaries, procedure, decision
  branches, and verification.
- **`references/`:** conditional depth, schemas, rubrics, and evidence read on
  demand when the skill explicitly points to them.
- **`scripts/`:** deterministic checks that code enforces better than prose
  (such as `inspect_model.py`, `slopcheck.py`, `citation-lint.py`).

Link authoritative playbooks or references instead of duplicating their rules.

## Shaping `SKILL.md`

1. **Frontmatter:** `name` matching the kebab-case directory name, and a quoted
   `description` (quoting prevents YAML colon parsing bugs that silently drop
   skills in Pi). Put all invocation cues and exclusions in `description`,
   shaped as `"[Job or outcome]. Use when [triggers]. Not for [adjacent
   task]."` Set `disable-model-invocation: true` for owner-invoked skills that
   should not consume global auto-selection budget.
2. **Start at execution:** do not repeat "When to use" in the body. Open with a
   one- or two-sentence goal, then boundaries and preconditions.
3. **Procedure:** keep stages ordered only where dependencies require it. State
   the positive action to take rather than long lists of prohibitions; reserve
   hard bans for safety boundaries, code gates, or recurring failure modes.
4. **Harness neutrality:** avoid hardcoding one harness's tool names
   (`delegate`, `ask_user_question`, `memory_search`, `$PI_SCRATCHPAD`) as the
   only path. Describe the capability and note harness-specific fallbacks when
   needed so the skill works in both Antigravity CLI and Pi.
5. **Conditional links:** agents skip undirected links. Whenever you cite a file
   in `references/`, say exactly when to read it and what to extract.
6. **Verification:** include runnable checks only when you want them executed
   every time the skill runs.

## First-real-case method and testing

For a new skill, solve one hard representative case manually first, then turn
the working steps into the draft.

To verify a new or revised skill, open a fresh session on a real task and watch
two things: whether it triggers cleanly and which steps get skipped. Tighten
the `description` for triggering misses, delete or rewrite steps that keep
getting skipped, and run `slopcheck -w` on the prose. Leave drafts uncommitted
until you review them by hand.
