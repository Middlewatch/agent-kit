---
name: project-scaffold
disable-model-invocation: true
description: "Stand up a new project's day-one skeleton with repo, gate script, test harness, and docs. Owner-invoked."
---

# Project scaffold

Build the day-one repository skeleton defined in `references/project-layout.md`.

If the project directory or git repo already exists, inspect it first and adopt
in place where existing work can be preserved. Apply the global guide's Owner
Gates before replacing or deleting anything.

## Questions to settle

- Project slug and one-sentence purpose.
- Language, chosen for fast startup, low memory, fast builds, clear data
  structures, and readability; confirm with the owner when unclear.
- Binary or library. If a current language pack exists under
  `~/agent-kit/reference/coding-languages/<lang>/`, check its `CONVENTIONS.md`.
- Remote now or later (default: local private repo until the owner asks to add
  a remote).

## Steps

1. **Shape:** place the repo at `~/agent-kit/projects/<slug>/` following
   `references/project-layout.md`.
2. **Repo and `.gitignore`:** run `git init` and write a grouped `.gitignore`
   covering `.local/`, build outputs (`zig-out/`, `.zig-cache/`, `dist/`,
   `/build/`, `target/`, compiled binary), caches (`__pycache__/`, `*.py[cod]`,
   `.venv/`, `node_modules/`), scratch (`scratch/`, `*.tmp`, `*.log`,
   `HANDOFF.md`), secrets (`.env`, `*.key`, `*.pem`, `*.secret`), and editor
   files (`*~`, `*.swp`, `.DS_Store`).
3. **Gate script:** add `scripts/verify.sh` (or `make check`) as the single
   definition of green, running the build, formatter check, linter, and tests
   appropriate for the language. Skip checks the ecosystem lacks rather than
   adding empty stubs.
4. **Toolchain pin:** record or pin the toolchain version (for example `go.mod`,
   `rust-toolchain.toml`, or a version check in `scripts/verify.sh`) and keep
   dependencies checksum-pinned.
5. **Test shape:** create `tests/` and `fixtures/` with an external conformance
   test driving the real binary or public surface (Python stdlib `unittest` is
   a zero-dependency default for CLI conformance). Add `contracts/` when the
   project exposes a wire protocol or file format.
6. **CI (when remote exists):** add a minimal workflow that runs the same gate
   script so local and CI checks cannot diverge. If no remote exists yet, note
   CI as deferred in the handoff report.
7. **Docs:** create `docs/specs/` and `docs/adr/` lazily as needed, plus a
   concise `README.md` with thesis, build, and gate commands.
8. **Project `AGENTS.md`:** keep it short and limited to non-discoverable
   build, test, and architectural rules not already in global guidance.

## Verify

- Make one baseline commit ("scaffold <slug>: repo, gate, tests, docs") with
  the gate green.
- Break one check once, watch the gate fail, and revert so you know the gate is
  real.
- Report what was created, what was deferred, and which owner choices remain.
