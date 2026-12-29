# Tools

Harness adapters and companion scripts owned by the kit. `deployments.json`
declares any kit-linked PATH executables (currently `slopcheck` inside
`skills/slopfix/`), which `bin/install` links into `~/.local/bin` and
`bin/check` verifies.

| Tool | What it does |
|---|---|
| `journal-adapters` | Stop hook (`antigravity.py`) that publishes Antigravity CLI turns into the AutoJournal corpus; run by the harness, not linked onto PATH |
