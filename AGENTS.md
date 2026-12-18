## Repository map

- `skills/cgpilot/` is the installable skill. `SKILL.md` routes to `references/`. `stages/` holds per-stage steps that `scripts/stage.py enter` prints; keep them unlinked from `SKILL.md`. `scripts/` are standard-library Python helpers. `assets/PROJECT.md` is the project record template.
- `plugins/cgpilot/` is the Codex plugin. `.agents/plugins/marketplace.json` lists it. Its `skills/cgpilot/` is a copy that `python3 plugins/sync.py` refreshes; never edit it by hand.
- `agents/` holds every helper role twice: `*.toml` for Codex and `*.md` for Claude Code, with identical description and instructions.
- `docs/` is for people: install, stages, production guide and examples. `tests/` holds the offline suite and `behavior.yaml` prompts.

## Working rules

- Keep skill links inside `skills/cgpilot/`. Write skill and agent text in English, terse and positive. Use terms from `GLOSSARY.md`.
- After changing `skills/cgpilot/`, run `python3 plugins/sync.py`. After any change run `python3 -B -m unittest discover -s tests`. It checks links, role parity, stage files and helpers.
- Keep personal paths, names and project material out of the repository.

## Agent skills

### Issue tracker

Use GitHub Issues. See `docs/agents/issue-tracker.md`.

### Domain docs

Use a single glossary and decision log. See `docs/agents/domain.md`.
