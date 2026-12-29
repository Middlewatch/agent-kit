# FreeCAD Mentor revision ledger

## 2026-11-21 - First draft adapted from mentor for FreeCAD and FDM 3D printing

- Motivation: The owner wants a FreeCAD-specific version of `mentor` to learn parametric CAD for designing 3D-printed parts on his Qidi Plus 5 without the agent building models for him. Carries over the proven structure from `~/agent-kit/skills/mentor/LEDGER.md` (separating design questions from step-by-step walks, proper domain vocabulary, verifying against the installed toolchain, event-driven wiki record updates, and `D`/`I`/`N`/`Q` tags) while adapting verification to FreeCAD 1.1.4 and FDM print workflows.
- Change: New skill `freecad-mentor` with `SKILL.md`, read-only diagnostic script `scripts/inspect_model.py` (inspecting `.FCStd`, `.step`, `.3mf`, and `.stl` via installed FreeCAD Python modules), and `references/fdm-and-freecad.md` (FreeCAD 1.1 parametric habits, enclosed CoreXY FDM DFM defaults, and starter progression ladder).
- Draft checks: `slopcheck -w` on `SKILL.md`, `references/fdm-and-freecad.md`, and `LEDGER.md`; `~/agent-kit/bin/check --lint`; smoke-tested `scripts/inspect_model.py` against valid and intentionally broken `.FCStd`, `.step`, and `.stl` fixtures; pending first live FreeCAD mentoring session to refine UI-walk wording and trigger behavior.
- Outcome: pending the first FreeCAD modeling session.

## 2026-12-27 - Link shared teaching playbook and update retired teach exclusion

- Motivation: Shared pedagogical doctrine moved to `~/agent-kit/guidance/TEACHING.md` and `teach` was retired in favor of `practice`.
- Change: Referenced `~/agent-kit/guidance/TEACHING.md` at skill entry and replaced the `teach` exclusion in frontmatter with `practice`.
- Outcome: pending next FreeCAD mentoring session.
