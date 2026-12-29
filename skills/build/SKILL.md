---
name: build
disable-model-invocation: true
description: "Build the slices of a spec, or one agreed change, through tests, verification gates, and a single final review. Use when the owner says build, implement, continue, or resume. Not for planning or research."
---

# Build

Write code early and keep ceremony low. Git history is the execution log, and
the spec's slice checklist is the status when a spec exists.

## Outcome and boundaries

Success means every agreed slice is implemented and committed, the project's
verification gate passes on the final tree, living docs touched by the change
are updated in the same commit, one whole-diff review has been resolved, and a
short summary is reported in chat.

## Preconditions

Read the spec (if present), any relevant files in `docs/adr/`, and the target
code before editing. Note the base commit SHA for the final diff review.

For small changes without a formal spec: orient, implement, run the relevant
gate once, review your diff, and report.

## Procedure

Work per slice in dependency order:

1. **Orient.** Re-read the slice and the code it touches. Make reversible local
   calls and note them in the commit message; stop and ask if a decision is
   irreversible or contradicts the spec.
2. **Red, then green, at the agreed seam.** Add a failing check at the public
   boundary or agreed seam with expected values derived from the spec or an
   independent example. Implement the smallest clean change that passes. Keep
   committed tests aligned with the repo's test policy; park one-off probes in
   the scratchpad.
3. **Fast inner loop.** Run the compiler, typechecker, or single targeted test
   while iterating.
4. **Gate and update docs.** Run the project's gate script once when the slice
   is complete. Update any living doc (README, CLI help, contract) changed by
   the slice in the same commit. When adding a new gate invariant, break it
   once to confirm the gate catches it.
5. **Commit and tick.** Name the slice in the commit message (`S3: ...`) and
   check off the slice in the spec file in the same commit.
6. **One whole-diff review at the end.** Review `git diff <base>...HEAD`
   against the spec for defects, races, missing requirements, and unrequested
   scope. When the harness provides subagents (`invoke_subagent` in Antigravity
   CLI, `delegate` in Pi), run a fresh-context review child; otherwise perform
   a clean second-pass audit of the full diff yourself.
7. **Fix and report.** Resolve confirmed findings, re-run the gate once, commit
   the fixes, mark the spec `Status: done`, and report what landed, what the
   review caught, and anything left open.

## Stops and judgment

- Respect the global guide's Owner Gates before destructive or outward-facing
  actions.
- Stop and surface spec contradictions or missing owner decisions instead of
  guessing silently.
- Treat this procedure as a guide rather than rigid bureaucracy: adapt test
  depth and commit slicing to the actual complexity of the task.
