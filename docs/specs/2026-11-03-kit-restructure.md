# Kit restructure: public framework, personal overlay, per-model guidance

Multi-session plan, started 2026-11-03 from the S2 item of the gemini
harness session. Each session below is sized to one sitting and ends with
its artifact committed on the staging branch and the next session's inputs
named. Nothing in this plan is done until the owner and the agent agree the
system works; passing checks are evidence, not the verdict.

## Goal

The kit bootstraps the agent layer of any machine the owner uses (Fedora
server, CachyOS desktop, Termux phone, future hosts) and stays portable
across harnesses: a fresh or stale machine converges with one command, the
personal configuration for every harness travels with it, and the guidance
each model receives is composed from shared sections with per-family,
per-harness, and per-host overrides rather than hand-forked copies.

The end state the owner named: working in a vendor harness (Claude Code,
Codex, Antigravity CLI) feels like the same system as pi, with the harness
treated as part of the model rather than a separate environment.

## Success criteria

- A fresh clone of the public kit plus a personal overlay directory produces
  the owner's full setup through `bin/install --overlay ~/.agentkit`, with
  no scrub or filter step anywhere in the publish path.
- `bin/check` passes on every machine after `git pull` and
  `bin/install --sync`, including the phone.
- The kit's installer invokes no npm command. Pi's own installer may.
- Each harness receives a rendered guide and skill tree for its target;
  `bin/render --report` shows which sections vary for which qualifiers and
  `bin/render --diff <target>` shows what a target receives differently
  from base.
- The rendered guide for every target stays inside the 240-line budget.
- `bin/check --scan` on the public tree finds nothing, by construction.
- `tool-inventory --diff` in dotfiles reads the kit's agent tool manifest
  and prints nothing on a converged machine.

## Working agreements

- Build in a staging tree, never in the live `~/agent-kit`. The staging
  tree is a git worktree of the kit repo on branch `restructure`, placed
  outside the live checkout. The live kit keeps working through every
  session; the cutover is one merge plus one `bin/install`.
- Verify staged builds against a temporary `HOME` the way
  `tests/test_check.py` installs the fixture kit; never point a live harness
  environment variable at the staging tree.
- Dotfiles work (`dot_agentkit/`, `packages.toml` import) lives on a
  dotfiles branch and is reviewed with `chezmoi diff`; `chezmoi apply` runs
  only at cutover.
- The owner stays close to the loop: each session explains the code it
  adds, in prose the owner can read, before it lands. Small, named slices;
  a question that comes up mid-slice goes at the end of the turn that
  delivers the slice.
- Verification sized to the slice. The three kit gates (`bin/check`,
  `bin/check --lint`, `python3 tests/test_check.py`) run after a change to
  `bin/`, `deployments.json`, or an always-loaded file; tool suites run in
  their directories.

## Decisions made

- D1. Ownership split by audience. The kit declares what agents need:
  harnesses with install recipes, the owned tools, and the must-be-present
  agent tool set. Dotfiles (`packages.toml`) owns the human toolbelt and
  imports the kit's manifest so `tool-inventory --diff` sees one list.
  Amends the 2026-10-10 toolbelt-plan decision that the whole manifest
  lives in dotfiles.
- D2. Public framework plus personal overlay. The public repo ships the
  framework (installer, renderer, extensions, tools, generic skills,
  section scaffold, provider notes, lint). The personal overlay is
  `~/.agentkit`, rendered by chezmoi from `~/dotfiles/dot_agentkit/`, and
  the kit reads it through `bin/install --overlay DIR`. The boundary is a
  directory boundary: if the public tree ever needs scrubbing at publish
  time, the design has failed (ADR 0003 records why).
- D3. Secrets. Static API keys travel age-encrypted in dotfiles
  (`encrypted_` prefix) and render into the overlay at mode 0600. OAuth
  credentials (`pi/auth.json`, `claude/.credentials.json`,
  `codex/auth.json`, agy's token) are never synced; each machine logs in
  once.
- D4. npm exit. The installer runs no npm step; extension lockfiles are
  development-only. Owner packages load through pi `git:` sources. Codex
  installs from its GitHub release archive. Pi installs through its own
  installer, which uses npm internally; that is the accepted floor.
- D5. Guidance variation by composition. The guide and each skill are
  directories of ordered section files. A variant is a sibling file with a
  qualifier; lookup is most-specific-wins. A python renderer in the kit
  composes targets; no template language. Axes: model family (claude,
  openai, gemini, deepseek, kimi, glm, muse, grok, extensible), harness
  (pi, claude-code, codex, agy), host role (server, desktop, phone). The
  phone is a role row, not a fork.
- D6. Harness overrides are additions more often than rewordings, so a
  section file that exists only with a qualifier is included when the
  qualifier matches and is otherwise absent. Replacement is the only
  override semantics. Tie-break for single qualifiers: model, then
  harness, then role; a dotted combination beats any single. Open to
  revision if a harness turns up a footgun.
- D7. Sequencing: npm exit, renderer and section split, overlay contract,
  carve-out, recipes and sync, then visibility flip and republish.

## Facts the design leans on

Verified in the 2026-11-03 sessions; version-stamped facts drift.

- The five extension `package.json` files carry `devDependencies` only
  (types, typescript, vitest) and no runtime dependencies; pi loads the
  TypeScript directly.
- `https://pi.dev/install.sh` is an npm-based installer that fetches a
  standalone node 22 when none is present. There is no node-free pi.
- Codex releases ship `codex-x86_64-unknown-linux-musl.tar.gz` (rust-v0.166.0
  on 2026-11-03). Claude Code uses its native installer
  (`~/.local/share/claude/versions/`). agy is a standalone binary.
- Termux packages chezmoi and nodejs (`termux-packages/packages/chezmoi`,
  `.../nodejs`). Claude Code under Termux via npm is unverified.
- agy 1.4.12 reads `$HOME/.gemini` only; the symlink is the only relocation
  (inbox note 2026-11-03, upstream issue #155).
- Pi builds its system prompt from named sections and `prompt-sections`
  edits two of them in place on `before_agent_start`, where the session's
  model is known (ADR 0007). Pi reads `AGENTS.md` at session start.
- `guidance/AGENTS.md` (204 lines) carries no model-specific content today;
  the split is greenfield.
- Enabled pi model ids include opaque names (`fable`, `prism`, `inkling`,
  `precise`, `cheap`), so family classification needs a table keyed by
  `provider/model` with per-provider defaults, not a pattern.
- `pi/settings.json` holds the package list and provider choice and is
  gitignored; pi reads one settings file and does not merge.

## Architecture

### Four places, one install

```
~/agent-kit/            public framework, the install target (ADR 0009)
  bin/install --overlay ~/.agentkit --sync
  bin/render            composes build/<target>/ from sections
  build/                gitignored rendered targets
  <harness>/            links into build/ plus untracked harness state
~/.agentkit/            personal overlay, rendered by chezmoi (proposal below)
~/dotfiles/             chezmoi source: dot_agentkit/, packages.toml, secrets
~/<harness state>       OAuth logins, sessions, caches; never synced
```

### Overlay layout (proposal, settled in S3)

```
~/.agentkit/
  guide/                      personal sections and overrides
  skills/                     personal skills, same qualifier rules
  prompts/
  harness/pi/settings.json    rendered per machine by chezmoi
  harness/claude/settings.json
  harness/codex/config.toml
  harness/gemini/mcp_config.json
  deployments.local.json      bindings, advertised tools, recipes by role
  families.toml               provider/model -> family additions
  secrets/                    0600, from encrypted_ sources
```

### Render pipeline

```
sections (kit scaffold, overlaid by ~/.agentkit/guide)
  -> bin/render [target]   lookup: most-specific file per section, concat,
                           substitute {{kit}} and generated lists
  -> build/<target>/AGENTS.md, build/<target>/skills/<name>/SKILL.md
  -> harness links: claude/CLAUDE.md -> ../build/claude-code/AGENTS.md ...
```

Targets: one per single-vendor harness per role (`claude-code`, `codex`,
`agy`, each with a role suffix when a role override exists), plus pi's base
target per role. Pi selects per family at runtime: a kit extension composes
the guide section for the session's family on `before_agent_start`, so a
`/model` switch gets the right wording without a re-render.

### Lookup rule

For section `NN-name.md` and target (family F, harness H, role R), the
renderer takes the first existing file in this order:

```
NN-name.F.H.R.md  NN-name.F.H.md  NN-name.F.R.md  NN-name.H.R.md
NN-name.F.md      NN-name.H.md    NN-name.R.md    NN-name.md
```

A file with a qualifier and no base is included when its qualifiers all
match and skipped otherwise. The overlay's `guide/` is searched before the
kit's scaffold at every step.

### Maintainability guards

- `bin/render --report`: section-by-qualifier matrix.
- `bin/render --diff <target>`: what the target gets differently from base.
- `guidance/providers/<family>.md`: what that family's prompting guide says
  that differs; each override's first line names the point it answers, and
  an override without one is a lint warning.
- Rendered-line budget: 240 lines per target, checked after render.

## Open decisions

- O1. Family table and model cleanup. Decide the family set and the
  `provider/model` mapping when S2 reaches it, and prune `enabledModels` to
  the models actually used from the experiments. Not to be built ahead of
  need.
- O2. Section granularity for the current guide. Candidate split: owner
  introduction, owner gates, working rules, writing style, execution
  style, estate layout, journals and wiki, session hygiene, housekeeping.
  Settle while splitting in S2.
- O3. Pi per-family skills. Pi lists skills at startup from one tree and
  reads a `SKILL.md` body on use, so a family variant of a skill body has
  no runtime switch in pi today. Candidates: render pi's skill tree for the
  machine's default family and accept the gap; have the kit's
  `skill-inline` extension substitute the family variant at expansion
  time; or keep skill bodies family-neutral and vary only the guide.
- O4. First families to scaffold. Claude, openai, and gemini have harnesses
  behind them; the rest wait for a reason.
- O5. Harness recipes by role: install, update, and version commands per
  (harness, role), including the phone's npm-based pi and whichever
  harnesses exist under Termux. Decide whether `--sync` installs or only
  reports with the one-liner.
- O6. Cutover and visibility flip timing. ADR 0003 and the pre-push scan
  keep `main` publish-clean already, so flipping private early buys freedom
  rather than safety.
- O7. Whether `docs/specs/` is the right home for an in-progress plan
  (the directory's stated contents are completed build specs). Move to
  `docs/plans/` if a second plan appears.

## Sessions

### S1. npm exit

Inputs: D4, the dev-only lockfile fact, codex release asset names.
Work: remove the extension npm step from `bin/install`; `npm ci` moves to
a documented test-time command per extension; pi settings template uses
`git:github.com/Middlewatch/<pkg>` sources with a local override for dev
checkouts; `deployments.json` harness entries gain `install`, `update`,
and `version` fields with codex as a release archive. Prerequisite: commit
the uncommitted gemini-harness work on `main` so the `restructure` branch
starts from it.
Artifact: branch `restructure` with S1 committed; the three kit gates pass
in the staging tree; `git status` in the live kit shows no lockfile churn
after a fixture install.

### S2. Renderer and section split

Inputs: D5, D6, O2, O3, O4.
Work: `bin/render` (python3, no dependencies beyond the standard library);
split `guidance/AGENTS.md` into `guidance/guide/NN-*.md`; `build/` target
tree; harness links repointed at `build/`; pi package `skills` entry and
the three skills links repointed; `--report`, `--diff`, rendered-line
lint; family table and runtime selection in `prompt-sections`; provider
notes for the first families.
Artifact: `bin/render` renders every target byte-identical to today's
`AGENTS.md` for the base target before any override exists (the regression
check); first real override authored for one family with its reason line.

### S3. Overlay contract

Inputs: D2, D3, overlay layout proposal.
Work: `bin/install --overlay DIR`; settings render from kit template plus
overlay file for pi, Claude Code, Codex, agy; `bin/check` verifies the
overlay (present, rendered, permissions on secrets); fixture kit gains an
overlay fixture.
Artifact: fixture install with an overlay reproduces a configured harness
set in a temporary `HOME`.

### S4. Carve-out

Inputs: S2 and S3 landed.
Work: move personal sections, personal skills, `deployments.local.json`,
harness settings, and family additions into `~/dotfiles/dot_agentkit/`;
age encryption configured in chezmoi with one key per machine; public tree
scan clean with no filtering; ADR superseding 0003 (one repo, one npm
package) and amending 0009 (overlay).
Artifact: `chezmoi diff` shows the overlay; staging tree `bin/check --scan`
clean; ADRs committed.

### S5. Recipes and sync

Inputs: D1, O5.
Work: `bin/install --sync` (pull with rebase and autostash, refuse on
conflict; harness install or update per recipe and role; rebuild a tool
only when its source hash changed; render; check); agent tool manifest in
the kit; `packages.toml` imports it; `system-tools-index.md` advertised
rows generated from the manifest.
Artifact: `--sync` converges a deliberately staled fixture; dotfiles
`tool-inventory --diff` reads the kit manifest.

### S6. Cutover and publish

Work: merge `restructure` to `main`; `chezmoi apply` on willow; `bin/install
--overlay ~/.agentkit`; repeat on battlestation, stealth, the phone; flip
visibility per O6; republish with an adopter-facing README.
Artifact: `bin/check` green on every machine; the live kit is the merged
tree; the staging worktree removed.

## Cutover procedure (S6 detail)

1. Live kit: `git status` clean, gates green on `main`.
2. Staging: gates green on `restructure`; fixture install with overlay green.
3. Dotfiles: `chezmoi diff` reviewed; `chezmoi apply`; `~/.agentkit` present.
4. Kit: merge, `bin/install --overlay ~/.agentkit`, `bin/check`.
5. Open one session per harness and confirm the rendered guide and skills
   load (the same checks the gemini session left open: skills resolve
   through the link, the guide lands).
6. Only then the next machine.
