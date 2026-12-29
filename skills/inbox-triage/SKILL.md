---
name: inbox-triage
disable-model-invocation: true
description: "Triage, sort, or clear the capture inbox with the owner. Owner-invoked."
---

# Inbox triage

Read `~/agent-kit/inbox`, screen every note for durability, propose a home or
deletion for each, and execute the owner's rulings cleanly.

## Outcome

An inbox empty of triaged notes, atomic commits pairing each promotion with its
inbox deletion, and a wiki passing `bin/lint-wiki`. Deleted notes remain
recoverable in git history.

## Owner ruling required

Every disposition requires the owner's approval before promoting into the wiki
or deleting a note.

## Procedure

1. **Inventory.** List `~/agent-kit/inbox/*.md` (excluding `README.md`). Read
   each note in full; if more than ~12 notes are queued, write a scratchpad
   script to summarize titles, dates, and claims, then spot-check raw notes as
   needed.
2. **Screen for durability.** Apply `~/agent-kit/wiki/OKF_PROFILE.md`: will
   this still hold true in six months without active upkeep? Verified behavior,
   research findings, and settled decisions with rationale pass. Transient
   layouts, status snapshots, and one-off checklists rot and should be deleted.
3. **Propose a home.** Match each surviving note to a specific destination file
   (or propose amending an existing note when it updates or contradicts one):

| Note content | Destination |
|---|---|
| Tool caveat, OS quirk, library behavior | `~/agent-kit/wiki/reference/` |
| Coding-language convention or pack update | `~/agent-kit/reference/coding-languages/<lang>/` |
| Machine hardware, layout, or local services | `~/agent-kit/MACHINE.md` |
| Research finding or topical knowledge | `~/agent-kit/wiki/knowledge/` |
| Harness, extension, or runtime behavior | `~/agent-kit/wiki/platform/` |
| Inference hardware, serving, model eval | `~/agent-kit/wiki/infra/` |
| Owner facts and learning preferences | `~/agent-kit/wiki/personal/` (`privacy: local`) |
| Day-job domain knowledge | `~/agent-kit/wiki/work/` |
| Single-project detail | That project's docs or skills |

4. **Collect rulings.** Present notes in batches using the harness's
   interactive question tool (`ask_question` in Antigravity CLI,
   `ask_user_question` in Pi) or numbered tagged batches in chat (`D1`, `D2`,
   ...) when the backlog is large. For each note state the claim in one line,
   put your recommended option first (`Promote to <path>`, `Amend <path>`,
   `Route to <file>`, or `Delete`), and give a one-sentence reason.
5. **Execute.** Rewrite promoted notes into clean standalone destination format
   (with the four wiki frontmatter keys required by `OKF_PROFILE.md` and no
   capture-time framing). Use `git rm` on the inbox file and commit the
   addition/amendment together with the removal.

## Verification

```bash
cd ~/agent-kit/wiki && python3 bin/lint-wiki && python3 bin/gen-indexes
~/agent-kit/bin/check
```

Commit regenerated indexes with the final triage commit and report counts of
promoted, amended, deleted, and deferred notes.
