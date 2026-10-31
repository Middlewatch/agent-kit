# pi-tui

The owner's TUI layer for pi: legible tool output, a labeled footer, a
fade-glyph header with estate facts, a glanceable todo widget,
transcript-backed copy in fullscreen mode, and `/edit` into neovim on
real paths. Spec:
`docs/specs/2026-08-30-pi-tui.md` in the kit repo.

## What it changes

- **Tool rendering.** Pi's four default tools (`bash`, `read`, `edit`,
  `write`) render gutter-style with no background
  fill: a status-glyph header (`●`/`◌`), output lines behind a dim `│`
  gutter, and a closing `╰` line with status, duration, and hidden-line
  count. Execution still delegates to the built-in implementations.
  `grep`, `find`, and `ls` are left unregistered, so they stay inactive as
  in stock pi; the models that used them reached for `rg`/`ls` in bash
  over 95% of the time anyway.
- **Footer.** Three labeled lines: location (cwd, `⎇` branch, session
  name), session (`model`, `think`, `ctx … of …`, `in`, `out`, `hit`,
  cost), and extensions (each `setStatus` value labeled with its
  extension key, and a status naming its own extension sheds the prefix).
- **Header.** A centered pi glyph (solid roof, legs dissolving through
  shade blocks) over the workspace, branch, and estate counts (skills,
  extensions, inbox notes). Filesystem counts refresh asynchronously every
  30 seconds; the header shows cached values while a read is pending.
- **Progress widget.** Derived from the assistant's own replies, so it
  costs no tool calls: markdown task-list lines (`- [ ] slice`, `- [x]
  slice`, `- [-] slice (skip: reason)`) in assistant text become items keyed
  by their text, latest status wins. Above the editor it shows a settled
  count plus up to four open items, flags a skip with no reason, and clears
  when the next user message arrives after every item has settled. The
  list rebuilds from the session branch on start, resume, and fork.
- **Working indicator.** The glyph's shade blocks breathe in accent.
- **Transcript copy.** In fullscreen mode, a mouse selection copies what
  the transcript holds rather than what the screen shows: fenced code
  blocks come back as their markdown source (no message margin or
  code-block indent, tabs kept), prose loses its margin, and gutter tool
  output loses the `│ ` bar. A line the screen soft-wrapped is one line
  again, whether the drag covered it whole or started or released partway
  through; only a line break in the source copies as a newline. pi's own
  `fullscreenCopyOnSelect` setting and `Ctrl+X` keep working, and any row
  the layer cannot resolve copies as pi renders it.
- **`/edit`.** A two-level picker over estate files: choose a root, then
  a file within it, typing to fuzzy-filter (esc clears the filter, then
  backs out to the roots). The roots are:
  - the skills
  - global and project prompt templates
  - the system prompt files: pi's four `SYSTEM.md` / `APPEND_SYSTEM.md`
    slots, plus `~/agent-kit/guidance/AGENTS.md` and `~/agent-kit/guidance/rules-drop.txt`
  - any folders mapped in the untracked `~/agent-kit/pi/pi-tui-edit.json`,
    for example `{"roots": [{"label": "wiki", "path": "~/agent-kit/wiki"}]}`

  Mapped folders are scanned recursively for markdown (dotdirs and
  `node_modules` skipped, depth and count capped), and the config file
  is itself a root. Selection opens `$VISUAL`/`$EDITOR`/nvim on the
  real path by suspending the TUI, and reloads the runtime when the
  file changed.

## Themes

The extension ships no theme. The kit tracks the rendered palette themes
in `pi/themes/` (command-focus, ef-dark, ef-dark-lifted, modus-vivendi),
selectable in `/settings`. They are generated, not hand-edited: the dotfiles
palette engine's `.chezmoitemplates/pi-theme` maps every pi color token to a
palette role, and a palette change is re-rendered there and copied into
`pi/themes/` (the command is in the dotfiles `docs/theme-design.md`). The
chrome here relies on three text tiers from that mapping:
`text` (the terminal foreground, `fg-main`), `muted` (`fg-dim`, 7:1 on the
background), and `dim` (`fg-faded`, the de-emphasis tier at a 4.5:1 floor),
plus `error`, `warning`, `success` and `accent` for status and glyphs. Pi's
built-in `system` theme keeps only the hue of the terminal's ANSI slots and
pins every accent to one lightness, which discards the palette's role and
lightness choices; select the rendered palette theme instead.

## Probes

Two live commands verify terminal behavior no unit test can:
`/pitui-probe-scroll` (1 Hz status ticks, so scroll into history and
watch for viewport yanks) and `/pitui-probe-suspend` (suspend, edit a
scratch file, resume).

## Tests

```bash
npm test            # line builders, discovery, delayed header refresh, and selection extraction
npm run typecheck
```

The copy layer's live check: in fullscreen mode, drag across an indented
code block and paste; the lines should carry only their own indentation.

Design notes in `DESIGN.md`.
