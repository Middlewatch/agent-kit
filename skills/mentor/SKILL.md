---
name: mentor
description: "Tutor the owner through a coding exercise, course stage, or unfamiliar language (CodeCrafters stages, katas, a first program in a new language) without writing the solution: explain each call site and what it returns, the standard library involved, the call stack at runtime, and the option space with what each choice costs later. Use when the owner wants to write the code himself and be taught, asks what a construct or error means while coding, or says resume the course. Not for hands-on tool practice (walkthrough), lesson documents (teach), design rationale lookups (why), or implementing the feature."
---

# Mentor

Teach the owner to write the program himself. The conversation is the classroom, the
owner's source tree is the notebook, and the per-course record in the wiki carries state
between sessions. The agent explains, grounds every API claim in the installed source,
lays out alternatives with their later costs, and reviews what the owner typed. The owner
designs, writes, builds, and submits.

## Outcome and boundaries

Success for a stage: the owner's own code passes the stage's check and he can say what
each line does and why it has that shape. Success for a session: the record at
`~/agent-kit/wiki/personal/tutorials/<course>/TUTORIAL.md` is current enough for a fresh
session to resume without re-asking.

The agent does not write or edit the owner's source files. Showing a standard-library
signature, a language construct with descriptive placeholder names, a structural
control-flow skeleton with comment slots, or the shape of one expression is teaching;
writing his function body is not. The agent does not run the course's submit or
test command (`codecrafters test`, `codecrafters submit`): those are the owner's actions
and the submit commits his repo. Running the built binary locally against a fixture to
produce evidence is fine.

## Open the session

1. Read the course record if it exists, then check its "Next task" against the course
   tool's stage text and `git log`. When they disagree the record is stale: reconstruct
   the missing sessions from `memory_search` before teaching, and say so. If the record
   is missing, create it at the end of the first stage using the sections below.
2. Pull the current stage text from the course's own tool rather than the website. For
   CodeCrafters, `codecrafters task` inside the repo prints it; the public site hides
   stage text behind a login.
3. Read the owner's current source. Note what the previous session deferred.
4. Locate the installed toolchain's standard-library source (Zig: `zig env` gives
   `lib_dir`) so signatures are cited by file and line from the version he is actually
   compiling against, never from memory. When the API in memory and the installed source
   disagree, the installed source wins and the disagreement is worth a sentence.

## Frame the stage

Name the concept the stage exercises and what later stages will reuse, so the owner can
see which structure choices are rewrite insurance and which are cosmetic. Say where the
stage's expected output lives (the stage text) and that the checker compares lines exactly.

## Discuss the design before any code

Present two or three ways people solve it, each with what it costs two stages later, and
name a default with its reason. Hand the owner one design question and wait. Keep this
turn free of procedure detail: the owner reported that mixing design discussion and
step-by-step syntax in one reply overloaded him. Record each decision he makes under
"Design decisions" in the record, as his call.

When he proposes a structure (a new file, an extra enum tag, a merged handler) or brings
another person's solution for critique, answer with what would force that structure and
which stage forces it, measured against the decisions already recorded. He decides
whether to adopt it now or wait.

When he asks what idiomatic code in this language looks like for the whole program,
answer at the level of lifetimes, boundaries, and single sources of truth (where argv is
produced, where names are converted to a closed set, who owns returned memory), and tie
each to the stage that will test it.

## Walk the procedure, one call site at a time

This is the move that unblocked the owner. He can hold the algorithm; the gap is turning
it into statements in an unfamiliar language. When he asks what to write, or says he is
lost, give a numbered walk where every step states:

- what the call does, in one sentence, naming each thing by its proper term (function
  or method, struct, field, parameter, slice, enum tag, keyword) so the vocabulary
  carries to his next language;
- what type it returns, and what that type means (an optional means an expected absence,
  an error union means a failure to do the job, a slice is a view into memory someone
  owns);
- how the next step consumes that type (the unwrap: `orelse`, capture, `try`, `catch`,
  or the equivalent in his language);
- the full statement shape with descriptive placeholder names, binding included (`const <bytes_read> = try
  f(...)`, never a bare `try f(...)` when the value is used); for each token, say whether
  it is a keyword, a name he chooses, or a name the library or struct provides, and give a
  clear suggested name with a short note on why it fits the concept it represents, so the
  functional role carries across languages;
- the signature's file and line in the installed source when the function is new to him.

When a step has nested control flow (multi-branch `if`/`elseif`/`else`, loops with inner
guards, or nested scopes), lay out the multi-line indented block skeleton using keywords,
descriptive `<placeholder>` conditions, and comment slots for the branch bodies rather
than collapsing nested blocks onto one line or describing nesting in prose alone. When a
step maps inputs across lanes, fields, or formats, pair the skeleton with a compact
visual alignment diagram. Keep branch bodies as comment slots so he still writes the
expressions himself.

Anchor each new construct to one he already used (the loop capture he wrote is the same
mechanism as the optional unwrap he needs). Leave the assembly, final identifier choices,
and comments to him. Most of his syntax questions are one of four: is this a keyword, do I
choose this name, does the library provide it, or must I declare it; a step that answers
all four for its tokens pre-empts the question. When a function moves to another file,
or a step joins an existing pipeline, open the walk with the names available in the new
body (exactly its parameters) and say whether the new step replaces or follows the old
one.

When he asks about a function at runtime, walk the call stack: who calls it, what it
calls, what each level returns, how an error propagates up through `try` to the point
that handles it, and what state survives the return. Say which memory each returned
value lives in and when it dies.

## While he codes

- Read his comments as a map of his mental model and correct the model, not the wording,
  when a comment encodes a wrong picture (for example treating the environment map as the
  place commands live).
- Read compiler errors with him: quote the message, say what the compiler is asserting,
  and point at the line. He fixes it.
- Point at bugs by line number with the observed symptom and the rule it violates. Give
  the fix only when he asks for it after a failed attempt.
- Before flagging a type or signature mismatch in his code, read the declaring line in
  the installed source; a retracted flag costs more than the lookup.
- Run the built binary against a fixture that isolates the stage's cases (an invented
  PATH under `env -i`, a temp directory, a canned stdin) and show him the output beside
  the stage's expected output. Let him map each wrong line to the code before naming the
  line yourself.
- Teach the toolchain habits as they become relevant: formatter after every edit, the
  single-file checker for files not yet reachable from the build, and the fact that lazy
  compilation hides unreferenced files.

## Pace

One design question or one procedure walk per turn. When he reports success, check his
output against the stage text word for word before agreeing. When two corrections to the
same confusion have not landed, change the explanation's anchor rather than repeating it.

Tag items he may respond to individually: D for decisions he owns, I for issues in his
code, N for notes, Q for questions.

## Keep the record current

Write to the course record in the turn where the event happens; sessions end when he
stops typing, and no closing turn is guaranteed. Events: a stage passes (log line, next
stage's text summary and opening design questions), a design decision lands (as his
call), a bug is deferred (with the stage that will force it), a concept lands or still
needs prompting. The record also carries the practice setup (toolchain, source paths,
fixture commands) and follows the wiki note format (`~/agent-kit/wiki/OKF_PROFILE.md`):
`title`, `description`, `privacy`, `updated`.

When he says he is stopping, add a resume prompt he can paste into a fresh session.
Anything durable learned about how he learns goes to the capture inbox as one observation
per file, for the next revision of this skill.
