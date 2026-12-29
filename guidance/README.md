# Guidance

The model-facing instruction layer of the kit. Every file an agent loads
globally or reads by reference lives here, so a stray instruction is edited in
one place instead of traced across the filesystem. Each harness directory
(`pi/`, `gemini/`) carries tracked links to the guide;
everything else here is read by `~/agent-kit/guidance/...` path or linked by
hand where it applies.

## AGENTS.md: the global guide

Loaded into every agent session: `pi/AGENTS.md` and `gemini/config/GEMINI.md`
link to it directly. If you forked the
kit, this file is yours: it describes the owner who wrote it, so rewrite it
front to back to describe yourself. Write it by hand and let agents edit it
sparingly, if at all. Use it to seed behavior preferences and the instructions
that should apply to every project and task on your machine.

`bin/check --lint` enforces that it carries no absolute home path or pattern
listed in the untracked `bin/forbidden.local.txt` (machine names, sibling
checkouts). Keep procedures in skills or linked docs, and machine facts in the
untracked `~/agent-kit/MACHINE.md`.

Owner Gates in `AGENTS.md` carry the deletion guard directly. A six-week,
42,909-call audit of a pre-execution hook extension (`pi-interlock`, retired in
git history) recorded zero catastrophic hits, so no code guardrail runs on tool
calls.

Project-level `AGENTS.md` files live in their own repos rather than here. Use them
sparingly and keep them to the bare minimum context an agent needs when it
loads inside that workspace.

## LOCATIONS.md and MACHINE.md.example

`LOCATIONS.md` defines the required bindings under `~/agent-kit/` (`wiki`,
`inbox`, `journals`, `reference`, `projects`) and the write contract for each,
plus the harness directories. Agents read it before writing outside the
current repo.

`MACHINE.md.example` seeds the untracked `~/agent-kit/MACHINE.md` (hostnames,
hardware, mounts, services, and extra roots that differ per machine). Copy it
by hand (`cp guidance/MACHINE.md.example ~/agent-kit/MACHINE.md`) and fill it
in; `bin/install` does not create it so machine identifiers never enter git.

## TEACHING.md: shared learning playbook

`TEACHING.md` holds the shared pedagogical rules read by the learning skills
(`mentor`, `freecad-mentor`, `walkthrough`, and `practice`). Keeping it out of
`AGENTS.md` leaves normal coding and debugging sessions unrestricted while
giving every tutoring and practice skill one consistent framework for KLI
routing, struggle-first nudging, deterministic verification, and retention
tracking.

## workspaces/: overlays for workspace roots

One directory per workspace root that wants standing instructions. Each holds
that root's `AGENTS.md`. The `projects` overlay carries the rules for software
work (git habits, language packs, committed tests) so the global guide stays
domain-free; `deployments.json` links it into the `projects` binding so it
travels with the kit. The other
overlays (research, experiments, day-job work) describe machine-specific roots,
so link them by hand (`ln -s ~/agent-kit/guidance/workspaces/research/AGENTS.md
~/research/AGENTS.md`). Managing the overlays here keeps every workspace instruction in one
editable place. Which roots exist on a given machine is a `MACHINE.md` fact.

## rules-drop.txt: pi's stock rules

`AGENTS.md` is the one rule set, read by every harness. The only pi-specific
file beside it is `rules-drop.txt`: the `prompt-sections` extension removes each stock rule it names, one per
line, from pi's `<rules>` section, so a stock line that pulls against the
guide ("Be concise", "ask whenever underspecified") stops reaching the model.
Antigravity CLI keeps its own system prompt and reads the guide alone.
