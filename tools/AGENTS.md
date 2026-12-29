# Tools

Kit-owned scripts and harness adapters (`tools/journal-adapters/`).
`slopcheck` lives inside `skills/slopfix/` and is linked onto PATH via
`deployments.json`.

- Run each tool's test suite in its own directory before committing
  (`python3 tools/journal-adapters/test_adapters.py`).
- Keep adapters dependency-free (Python standard library only) and fail-open so
  hook errors never disrupt a harness session.
