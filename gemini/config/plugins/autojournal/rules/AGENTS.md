## Session Recall (`autojournal`)

When a task depends on prior sessions, past decisions, or earlier debugging on
this machine, query the unified journal corpus before scanning raw transcripts:

- Search: `autojournal search <keywords> --limit 8` (2 to 5 specific terms; pass `--cursor <c>` for the next page)
- Inspect a hit: `autojournal get --episode <id> --revision <rev> --lines <start>-<end>` or read `~/agent-kit/journals/<path>` at the reported line range
- Check or refresh the index: `autojournal status` or `autojournal sync`
- Treat returned episodes as dated historical context rather than current truth until verified against files on disk.
