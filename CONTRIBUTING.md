# Contributing to cgPilot

## Report a problem

[Open an issue](https://github.com/viamindev/cgPilot/issues) with the prompt, what you expected, what happened, the client and model with its effort, and the stage the project was in. Remove private names, paths and source material. Issues are the request channel. Pull requests carry changes that an issue already describes.

## Change the skill

- Edit the skill only in `skills/cgpilot/`, then run `python3 plugins/sync.py` to refresh the Codex plugin copy in `plugins/cgpilot/`. A test compares them.
- Keep `skills/cgpilot/` installable on its own. Its links stay inside the skill folder. Docs and tests may link into it.
- Write skill text, agent prompts and records in English. Prefer one rule in one place: stage steps live in `stages/`, gate mechanics in `references/gates.md`, review rules in `references/review.md`.
- Each role has a Codex profile (`agents/*.toml`) and a Claude Code profile (`agents/*.md`) with the same description and instructions. Change both. A test compares them.
- `skills/cgpilot/stages/` is read through `stage.py enter`, never linked from `SKILL.md`. Stage names in `stage.py` and the file names must match.
- New terms go in the [glossary](GLOSSARY.md).

## Release

Set `metadata.version` in `skills/cgpilot/SKILL.md`, run `python3 plugins/sync.py` to carry it into the plugin, update the pinned tags in `docs/install.md`, then tag that commit `v<version>`. Raise the minor version for changes to stages, evidence files, role names or `state.json`, and the patch version for fixes. While the major version is 0, `stage.py status` warns on projects started with another minor version.

## Check a change

```sh
python3 -m pip install PyYAML
python3 -B -m unittest discover -s tests -v
```

CI runs the same suite on Windows and Linux with FFmpeg. For instruction changes, run the relevant entries of [tests/behavior.yaml](tests/behavior.yaml) against the previous revision. [tests/README.md](tests/README.md) covers the Blender and EffectCraft checks that need the real applications.
