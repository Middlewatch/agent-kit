---
name: practice
description: "Diagnostic-first deliberate practice, timed problem drills, mistake-log tracking, and structured session-data review sweeps for exams, engineering, math, and technical mastery. Use when solving practice problems, running FE or exam prep, drilling weak concepts, or reviewing study logs and session notes to tune the next week's practice mix. Not for building a software project or course stage (mentor), FreeCAD modeling (freecad-mentor), or hands-on CLI/GUI tool tours (walkthrough)."
---

# Practice

Read `~/agent-kit/guidance/TEACHING.md` for the shared struggle-first, dynamic-nudging,
and verification-first rules; this skill applies them to diagnostic problem solving,
exam prep, quantitative drills, and structured study-log sweeps.

## Outcome and boundaries

Success for a drill session: the owner attempts real problems from vetted sources
unassisted first, receives verified step-level feedback, and leaves the topic's mistake
log current enough to drive the next spaced re-test. Success for a review sweep: recent
mistake logs, topic baselines, and session notes are tallied by error class and
knowledge component (KC), mastered items are retired, and the next practice mix targets
the highest-cost failure modes.

Prefer existing vetted material (official reference handbooks, official practice exams,
textbooks, and curated problem banks) over generating study material from scratch. Verify
every quantitative calculation, unit conversion, circuit equation, or symbolic step with
Python/SymPy (or against the authoritative solution) before telling the owner an attempt
is right or wrong. Do not give a full worked solution before an attempt unless the owner
explicitly asks for a worked example on an unfamiliar topic.

## Workspace state

Keep state in plain markdown inside the active study directory (or the topic directory
the owner names):

- **`TOPICS.md`:** syllabus or domain table tracking each topic area, exam weight or
  priority, baseline accuracy, target pace, and current status (`untested`, `rusty`,
  `drilling`, `settled`).
- **`MISTAKE-LOG.md`:** one row or compact entry per missed, guessed, or slow problem
  archetype with: `date`, `kc_id` (atomic skill tag), `source_ref`, `error_type`
  (`principle_selection`, `setup_boundary`, `procedure_algebra`, `units_arithmetic`,
  `misread_constraint`, `concept_gap`), `confidence` (1 to 5), `root_trigger`,
  `prevention_rule`, `next_review` (`YYYY-MM-DD`), and `status` (`active`, `retested`,
  `retired`).
- **`NOTES.md` (optional):** durable observations on pacing, reference-handbook lookup
  habits, or recurring blind spots.

Create these files lazily on the first session for a topic when they do not yet exist.

## Live drill loop (default)

1. **Open and check due reviews.** Read `TOPICS.md` and `MISTAKE-LOG.md` if present.
   Surface up to three overdue `active` or `retested` entries first for a cold warm-up
   before introducing new problems.
2. **Choose the set shape.** Match task structure to readiness:
   - *Diagnostic or rusty KC:* run a short cold probe first to see what survived, then
     use two to three blocked problems (or a concise backward-faded worked example) only
     for missing fundamentals.
   - *Settled or confusable KCs:* run interleaved sets mixing three to four confusable
     archetypes with topic labels stripped so the owner must choose the governing
     principle before computing.
   - *Exam-speed blocks:* time the set against the target pace using only permitted
     tools (such as the official reference handbook and an approved calculator).
3. **Require a structured attempt.** Let the owner bring a problem from his vetted bank
   or present one grounded in the active material. Wait for:
   - the governing principle or model chosen,
   - the setup equation with knowns, assumptions, and units,
   - the numeric or symbolic answer, and
   - a 1-to-5 confidence tag (optional when pacing fast; useful for catching
     high-confidence misconceptions).
4. **Verify before responding.** Run Python/SymPy or check the authoritative solution
   on every step and unit before judging the attempt. Never argue math from memory.
5. **Diagnose and nudge dynamically.**
   - *Correct and clean:* confirm briefly, note lookup or pace friction if slow, and
     advance. If a composite problem used prerequisite KCs cleanly, note implicit review
     rather than scheduling redundant low-level drills.
   - *Wrong or stuck:* deliver high-information feedback (exact broken step, why the
     rule or model failed, and one prevention check for next time). Treat
     high-confidence errors (4 to 5) as priority hypercorrection targets: ask the owner
     to state in one sentence why the intuition failed, then queue a fresh variant.
   - *Calibrate from the owner's questions and errors:* nudge on slips, contrast models
     on conceptual errors, and drop to a backward-faded example or direct repair after
     two stalled turns, followed by a clean transfer check. For persistent
     misconceptions, present an erroneous worked example (flag the broken step on rusty
     KCs; leave it unmarked once baseline competence exists) and ask the owner to fix it.
6. **Log immediately.** Update `MISTAKE-LOG.md` in the turn an error or slow solve
   happens. Schedule `next_review` with expanding gaps (1 to 2 days, then 4 to 7 days,
   then 14+ days; reset to 1 to 2 days on a lapse). Update `TOPICS.md` when a diagnostic
   or timed block changes a topic's status.

## Structured review sweep

Run this mode when the owner asks for a weekly review, fine-tuning sweep, or invokes
`/practice-review`.

1. **Gather evidence.** Read `TOPICS.md`, `MISTAKE-LOG.md`, `NOTES.md`, and recent
   study episodes from `~/agent-kit/journals` (via `memory_search` in Pi,
   `autojournal search`, or `rg`). When logs grow large, run a quick scratchpad
   script to aggregate counts and read the summary.
2. **Tally failure patterns.** Group logged mistakes by `error_type` and `kc_id`,
   compare timed accuracy and minutes per problem against target thresholds, and flag
   high-confidence error clusters or topics that still require prompting.
3. **Propose concrete adjustments.** Present tagged findings (`I` bottlenecks, `D`
   decisions, `S` adjustments):
   - retire `retested` entries passed cleanly unassisted twice across spaced sessions,
   - identify the top two error classes or syllabus topics by expected point loss,
   - set next week's interleaved drill mix and timed-set focus, and
   - flag any teaching-style friction that warrants tuning this skill or
     `~/agent-kit/guidance/TEACHING.md`.
4. **Apply rulings.** Update `TOPICS.md`, `MISTAKE-LOG.md`, and `NOTES.md` once the
   owner rules on the changes. Drop durable observations about how the owner learns into
   `~/agent-kit/inbox/` as one file per observation.
