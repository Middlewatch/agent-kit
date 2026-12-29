---
name: spec
disable-model-invocation: true
description: "Grill the owner until a multi-session design is settled and write a concise spec. Owner-invoked. Not for a small change."
---

# Spec: grill, then write it down once

One conversation produces one spec at `docs/specs/YYYY-MM-DD-<slug>.md` (plus
any qualifying ADRs in `docs/adr/`). The rigor lives in resolving ambiguity
through structured questioning before writing code.

## Outcome and boundaries

Success is a committed or ready-to-review spec the owner confirms as accurate
and actionable. For a brand-new project, pair it with `project-scaffold` so the
gate exists before product code. Keep working notes in the session scratchpad.

## Sizing

- Small change with an obvious path: skip this skill, state your plan in two
  sentences, and implement.
- Multi-session effort or unclear boundaries: write one spec.
- Large or exploratory effort: keep slices coarse with slice 1 as a walking
  skeleton, and re-cut later slices after slice 1 lands.

## Procedure

1. **Read what exists.** Inspect the README, `docs/adr/`, existing specs, and
   the relevant code first. Look up codebase facts directly (or fan out a
   read-only subagent for wide trees) rather than asking the owner questions
   the code already answers.
2. **Grill in rounds.** Map open decisions by dependency and ask the current
   frontier each round. Use the harness's interactive question tool
   (`ask_question` in Antigravity CLI, `ask_user_question` in Pi) for discrete
   choices, and plain chat prose for open-ended questions. Keep going until the
   core claim fits in one falsifiable sentence with a concrete acceptance test
   and no load-bearing assumption stays implicit.
3. **Write the spec.** Draft once using the template below after confirming
   shared understanding.
4. **Confirm with the owner.** Present the spec path and the 2 or 3 highest-
   consequence decisions, fold in rulings, and stop before building unless asked
   to proceed.

## Spec template

```markdown
# <slug>

Date: YYYY-MM-DD   Status: draft | building | done

## Problem
Two to five sentences from the user's point of view.

## Outcome
One falsifiable claim and the check that decides it.

## Non-goals
Named temptations and why each stays out.

## Decisions
Settled implementation choices: modules touched, interface or schema changes,
and links to ADRs where written.

## Seams under test
Public boundaries the tests drive and any existing prior art. Prefer one high
seam over many internal mocks.

## Slices
Vertical tracer bullets in dependency order, each verifiable on its own:

- [ ] S1 <behavior made real>
- [ ] S2 <...> (after S1)

## Open questions
Deferred items and what each blocks.
```

## Decisions and blockers

- The owner rules on outcome, non-goals, test seams, and ADRs; the agent makes
  local implementation calls and states them explicitly in `Decisions`.
- Flag conflicts with existing ADRs rather than overriding them silently.
- If a design does not converge after honest grilling, report the unresolved
  forks instead of forcing a premature spec.
