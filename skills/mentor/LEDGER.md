# Mentor revision ledger

## 2026-10-25 - First draft from the CodeCrafters shell stage 7 session

- Motivation: The owner wants a repeatable tutor workflow for CodeCrafters courses and new languages, narrower than `walkthrough` (tool practice) and `teach` (lesson documents): the agent explains and reviews, the owner writes. Drafted after one real stage per `skill-author`'s first-real-case method. Evidence: the stage 7 session in `~/codecrafters-shell-zig` (passed, commit `b7bb62e`), the record at `~/agent-kit/wiki/personal/tutorials/codecrafters-shell/TUTORIAL.md`, and the 2026-10-25 inbox note `mentor-skill-needs-call-site-walkthroughs`.
- Change: New skill. Core moves observed to work: design discussion with option costs before code; a numbered call-site walk (call, return type, how the next step consumes it, signature file and line from the installed std) when the owner is lost; anchoring new constructs to ones he already wrote; evidence runs against a fixture with the owner mapping symptoms to lines. Observed failure folded in as a rule: mixing design discussion and syntax detail in one reply overloaded him. Owner-requested emphasis: call-stack explanations and the option space for each decision.
- Draft checks: Prose lint on SKILL.md and the record. No fresh-session trigger test yet; the next course session is the test.
- Outcome: pending the stage #ip1 session.

## 2026-10-28 - Second revision from three sessions of journal evidence

- Motivation: Owner asked for a review of the course sessions (10/25, 10/26-27, 10/28; 56 captured episodes in `~/.local/share/autojournal/journals/2026/10/`, sessions `2026-10-25T21-49`, `2026-10-26T02-05`, `2026-10-28T02-20`) for guidance tweaks. Findings: eight questions across the sessions were the same token-provenance question (is this a keyword, my name, a library name, or something I declare), including one caused by a walk step that omitted the binding; the 33-turn 10/26-27 session ended with no record update because sessions have no closing turn; names and steps carried across scope moves (`init.io` into `builtins.zig`, `takeDelimiter` dropped when the tokenizer arrived); six structural proposals and borrowed solutions were best answered by naming the stage that forces them; one wrong signature flag had to be retracted. Owner added that he wants each thing named by its proper term (function versus method, struct, field) so vocabulary carries across languages. Owner declined an "evidence ladder" rule for compile-versus-behaviour, saying the gap is already clear to him.
- Change: walk steps now show the full statement shape with binding and classify each token; each step names things by their proper term; scope moves open with the parameter list and say replace-or-follow; design section answers proposals with what forces them and when; type-mismatch flags require reading the declaring line first; "Close the session" became "Keep the record current" with event-driven writes; session open cross-checks the record against the course tool and git log.
- Draft checks: `slopcheck` on SKILL.md; fresh-session trigger test pending the next stage.
- Outcome: pending.

## 2026-12-16 - Descriptive placeholder names, visual control-flow skeletons, and alignment diagrams

- Motivation: Two refinements from recent course work. First, neutral placeholder names (`<count>`) hid what a variable represented conceptually, making it harder to carry idioms across languages. Second, during the Factorio Lua Stage 1a walkthrough (`base64.decode`), collapsing a nested guard `if` onto one line inside prose bullets obscured the block structure; switching to a multi-line indented skeleton with keywords, `<placeholder>` conditions, comment slots for branch bodies, and a 24-bit lane alignment diagram immediately clicked for a visual learner who wants to see semantic and keyword connections without being handed finished expressions.
- Change: Updated "Outcome and boundaries" and "Walk the procedure, one call site at a time" to use descriptive placeholder names with suggested identifiers and rationale, clarify that structural control-flow skeletons with comment slots count as teaching, and require multi-line indented block skeletons plus compact visual alignment diagrams for nested control flow and lane/field mappings.
- Draft checks: `slopcheck` on `SKILL.md` and `LEDGER.md`; `bin/check --lint` on the kit tree.
- Outcome: pending next course sessions.

## 2026-12-27 - Shared teaching playbook, promoted inbox observations, and conditional coding moves

- Motivation: Owner requested a research-backed overhaul of text-based teaching across the kit (`~/agent-kit/wiki/knowledge/learning/text-based-teaching-frameworks-for-ai-tutors.md`) plus promotion of five pending `mentor` observations in `~/agent-kit/inbox/` (2026-10-25 through 2026-11-16) and retirement of `teach`.
- Change: Linked `~/agent-kit/guidance/TEACHING.md`; updated description exclusions for `practice` and `freecad-mentor`; added machine-cost-first construct introductions, PRIMM trace-and-predict for unfamiliar mechanisms, tree-anchored concept answers, divergence tables beside reference implementations, statement-sequencing as a fifth syntax-question type, delta-shrinking/backward fading plus text Faded Parsons on stalled idioms, and lead-and-reveal debugging with child-process argv diagnostics.
- Draft checks: Pending `slopcheck -w`, `bin/check --lint`, and owner edit pass.
- Outcome: pending next course session.
