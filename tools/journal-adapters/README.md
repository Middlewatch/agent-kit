# Journal adapters

Stop-hook scripts that publish each completed turn from a first-party harness
into the AutoJournal corpus, so `memory_search` in pi recalls work done in
Claude Code and the Antigravity CLI. Pi needs none of this: the
autojournal extension captures pi turns in-process.

Each script is standalone Python (standard library only). It reads the
harness's hook payload on stdin, rebuilds the turn, and pipes one payload to
`autojournal capture`, which owns identity, dedupe, and publication. A hook
never blocks or fails a session: any error means no capture.

| Script | Harness | Capture policy | Turn source |
|---|---|---|---|
| `claude_code.py` | Claude Code | `cc-stop.v4` | transcript named in the Stop payload |
| `antigravity.py` | Antigravity CLI | `agy-stop.v1` | transcript named in the Stop payload |

The policy each script follows is spelled out in its docstring.
`claude_code.py` is the adapter AutoJournal shipped before its 2.0 release
removed it, restored unchanged.

## Wiring

The `autojournal` binary must be on PATH or at `~/.local/bin/autojournal`;
without it every hook is a silent no-op.

- **Antigravity CLI**: nothing to do. `~/agent-kit/gemini/config/hooks.json`
  is tracked and names `antigravity.py` directly.
- **Claude Code**: `~/agent-kit/claude/hooks/autojournal_capture.py` is a
  tracked link to `claude_code.py`. The harness settings file is machine
  state, so add the hook there once per machine:

  ```json
  "hooks": { "Stop": [ { "hooks": [ { "type": "command", "command": "python3 ~/agent-kit/claude/hooks/autojournal_capture.py" } ] } ] }
  ```

## Testing

```bash
python3 test_adapters.py
```

The suite runs each hook against a fake binary and asserts on the payload.
Its last class runs both against the installed `autojournal` in a
scratch journal root and is skipped when the binary is absent.

To watch a real session publish without touching the corpus, export
`AUTOJOURNAL_HOOK_ROOT` and `AUTOJOURNAL_HOOK_INDEX` before starting the
harness; the hooks pass them to the binary as `--root` and `--index`.
