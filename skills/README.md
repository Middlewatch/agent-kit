# Skills

Agent skills for any harness.

Each top-level directory is one skill. Pi loads this directory through the
kit package (`package.json` declares `./skills`); `~/agent-kit/gemini/config/skills`
is a tracked link onto it. Adding, renaming, or
editing a skill needs no relinking.

See [`AUTHORING.md`](AUTHORING.md) for general recommendations for how to write your own skills

## Deployment

Everything here is global: pi loads the kit as a package, and the `gemini/`
harness directory links `config/skills` here. A skill meant for one
workspace lives in that workspace's own `.pi/skills` or `.agents/skills`
instead.
