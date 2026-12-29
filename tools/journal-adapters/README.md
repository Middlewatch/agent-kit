# Journal adapters

Stop-hook script that publishes each completed turn from a first-party harness
into the AutoJournal corpus, so `memory_search` in pi recalls work done in
the Antigravity CLI. Pi needs none of this: the
autojournal extension captures pi turns in-process.

The script is standalone Python (standard library only). It reads the
harness's hook payload on stdin, rebuilds the turn, and pipes one payload to
`autojournal capture`, which owns identity, dedupe, and publication. A hook
never blocks or fails a session: any error means no capture.

| Script | Harness | Capture policy | Turn source |
|---|---|---|---|
| `antigravity.py` | Antigravity CLI | `agy-stop.v1` | transcript named in the Stop payload |

The policy is spelled out in its docstring.

## Wiring

The `autojournal` binary must be on PATH or at `~/.local/bin/autojournal`;
without it every hook is a silent no-op.

- **Antigravity CLI**: nothing to do.
  `~/agent-kit/gemini/config/plugins/autojournal/` is a tracked native plugin
  carrying `hooks.json` (which invokes `antigravity.py`) and `rules/AGENTS.md`
  (CLI recall guidance). Toggle it with `agy plugin enable|disable autojournal`.

## Testing

```bash
python3 test_adapters.py
```

The suite runs the hook against a fake binary and asserts on the payload.
Its last class runs it against the installed `autojournal` in a
scratch journal root and is skipped when the binary is absent.

To watch a real session publish without touching the corpus, export
`AUTOJOURNAL_HOOK_ROOT` and `AUTOJOURNAL_HOOK_INDEX` before starting the
harness; the hooks pass them to the binary as `--root` and `--index`.
