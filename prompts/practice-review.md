---
description: Run a structured review sweep over study logs, mistake patterns, and recent sessions
argument-hint: "[topic or study directory]"
---
Load `~/agent-kit/skills/practice/SKILL.md` and run its **Structured review sweep**
mode for: ${@:-the active study directory (ask me which topic directory to review if unclear)}.

Read `TOPICS.md`, `MISTAKE-LOG.md`, `NOTES.md`, and recent relevant sessions from
`~/agent-kit/journals` (via `memory_search` in Pi, `autojournal search`, or `rg`).
Tally mistakes by `error_type` and `kc_id`, check pace and accuracy
against targets, and propose tagged adjustments (`I`, `D`, `S`) for next week's
interleaved drill mix before editing any records.
