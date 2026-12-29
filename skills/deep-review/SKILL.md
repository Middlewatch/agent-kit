---
name: deep-review
disable-model-invocation: true
description: "Independent findings report over a bounded code region, with every finding refuted in writing first. Use when the owner asks for a deep review, audit, or security or correctness sweep. Review only; the report is the deliverable."
---

# Deep review

Produce an evidence-backed findings report over a bounded code region. Every
retained finding is traced to exact lines and tested against refutation before
shipping. Remediation waits on the owner's decision after reading the report. A
clean report is a good outcome; inventing a weak finding erodes trust in every
real one.

Write intermediate sections (scope contract, dismissals, findings) to disk as
you go so long reviews survive context compaction.

## 1. Scope contract

Record at the top of the report before reading code:

- **Paths:** exact files or directories in scope.
- **Depth:** `full-read` (every line) or `seam-read` (boundaries, contracts,
  and error paths whole; internals on demand).
- **Exclusions:** vendored code, generated outputs, or fixtures, with reasons.
- **Baseline:** `git log --oneline -1` plus the current test or gate status.

If the region is too large for one pass at the declared depth, propose a split
before starting.

## 2. Read at declared depth

Read whole files at `full-read` depth, including glue, config, and boilerplate
files that skimmers miss. If a language pack under
`~/agent-kit/reference/coding-languages/<lang>/CONVENTIONS.md` exists and still
matches the installed toolchain, skim it first for known bug classes.

## 3. Interrogate

Check each unit systematically:

1. **Control flow:** unreachable branches, exceptions mid-condition, inconsistent
   state across exits.
2. **State and concurrency:** shared writers, ordering assumptions, mutations
   across `await`/yields/callbacks, persistence across restarts.
3. **Resources:** files, locks, allocations, and subscriptions released on every
   error path and early return.
4. **Failure handling:** half-mutated state after errors; swallowed exceptions
   or fallback defaults hiding real bugs.
5. **Untrusted inputs:** origin of every boundary value and what breaks parsing
   or bounds.
6. **Types and casts:** unchecked assertions, narrowing casts, or unreachable
   assumptions.
7. **Unenforced assumptions:** invariants the code assumes without a check or
   type boundary enforcing them.
8. **Cross-file contracts:** read the caller and callee sides of every boundary
   you touch.

For recent diffs, ports, or new packages, also check
`references/change-review-criteria.md`.

## 4. Record dismissals

Before leaving each non-trivial file, log every candidate you examined and
dismissed, with the concrete reason. Re-promote any candidate whose written
dismissal turns out weak.

## 5. Prove or refute each candidate

Argue the code's side as hard as possible: search for the guard, type, or
invariant that blocks the bug. Keep a candidate only when refutation fails:

- Cite exact `file:line` locations.
- Trace the full chain: entry point -> precondition -> impact.
- Check whether the behavior was deliberate.

## 6. Independent verification and demonstration

Re-check every retained finding from the author's perspective (verify line,
type, caller constraint, and test coverage).

- For every `CRITICAL` and `MAJOR` finding, run a fresh-context refutation pass
  when the harness provides subagents (`invoke_subagent` in Antigravity CLI,
  `delegate` with `agent: "refuter"` in Pi, using `references/verdict.schema.json`).
  At `full-read` depth on a security or persistence boundary, also run a second
  independent critic pass over the scope contract.
- Before calling a finding theoretical, attempt a minimal reproduction in the
  scratchpad against a copy or scratch instance without mutating the repo or
  live data. Record what you tried if it did not trigger.
- Gate any static analyzer or automated tool output against a file you already
  read before trusting it (see `references/tool-gate-incidents.md`).

## 7. Reconcile and write report

Verify every file in scope was covered, every opened cross-file thread was
traced or dismissed with a reason, and every tool was gated. Save the report to
`.local/artifacts/review-<YYYY-MM-DD>-<slug>/REPORT.md` (or the path the owner
requested):

```markdown
# Deep review: <project> / <region>

**Scope contract:** <paths> | depth: <full-read|seam-read>
**Excluded:** <what and why>
**Baseline:** `<commit>`, gate: <pass/fail counts>
**Date:** <YYYY-MM-DD>

## Findings

### [A-01] <one-line claim> | <CRITICAL|MAJOR|MINOR|NOTE>
- **Where:** `path/to/file.ext:120-134`
- **Class:** <CWE or bug class>
- **Chain:** entry -> precondition -> impact
- **Survived because:** <refutation attempted and why it failed>
- **Evidence:** <demonstrated: how | theoretical: what was tried>
- **Fix direction:** <one or two sentences>

## Dismissed

| Candidate | Where | Why dismissed |
|---|---|---|

## Out of scope, observed

- <one line each>

## Reconciliation

- Files in scope: N/N at declared depth
- Cross-file threads: N traced, N dismissed
- Dismissed candidates: N recorded
```

Severity guide: `CRITICAL` (reachable wrong behavior, data loss, security hole,
or broken gate), `MAJOR` (uncommon realistic defect or broken boundary contract),
`MINOR` (bounded defect or unenforced assumption), `NOTE` (missing test or
maintainability observation). Close in chat with user-visible impact first,
latent findings next, overall health, and scope exclusions.
