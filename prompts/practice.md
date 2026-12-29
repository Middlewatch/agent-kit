---
description: Run a diagnostic-first deliberate practice or timed drill block
argument-hint: "[topic, problem source, or study directory]"
---
Load `~/agent-kit/skills/practice/SKILL.md` and `~/agent-kit/guidance/TEACHING.md`,
then run a live drill session on: ${@:-the active study directory (ask me which topic or problem bank we are drilling if unclear)}.

Defaults unless I say otherwise:
- Check `MISTAKE-LOG.md` for overdue reviews first.
- Require my attempt (principle, setup, answer, 1-to-5 confidence) before feedback.
- Verify quantitative work with Python/SymPy before judging correctness.
- Keep turns brief, nudge dynamically from my questions and errors, and update
  `MISTAKE-LOG.md` as we go.
