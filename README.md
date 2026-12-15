# cgPilot

[![Check cgPilot](https://github.com/viamindev/cgPilot/actions/workflows/check.yml/badge.svg)](https://github.com/viamindev/cgPilot/actions/workflows/check.yml) · [Install](#install) · [Sample brief](docs/street-at-dusk.md) · [Skill](skills/cgpilot/SKILL.md) · [MIT](LICENSE)

**Art direction and shot production for Blender, through Codex.** Describe what the audience should feel. cgPilot helps choose a camera, find real materials and models, and decide which part of the shot needs a closer look.

> **You** — The wet street looks good, but everyone misses the person in the doorway. What would you try first? Just talk me through it.
>
> **Example reply** — I'd keep the camera locked and break up the brightest reflection where it crosses the foreground. Leave a shorter streak under the doorway to lead the eye back. If the person still disappears at thumbnail size, try a narrow edge light on the shoulder. Test the reflection first so we know which change helped.

## Install

Choose one method. Planning and critique work in Codex without opening Blender.

### Quick start

Paste this into Codex with the [skill installer](https://learn.chatgpt.com/docs/build-skills) available.

```text
$skill-installer install https://github.com/viamindev/cgPilot/tree/main/skills/cgpilot
```

Open a fresh chat and type `$cgpilot`. If it does not appear, restart Codex. This installs the core skill. It works solo. For updates through Git or the optional Scout, use the linked setup below instead of installing a second copy.

### Linked setup with Scout

On macOS or Linux, clone once per machine. Inspect the files before linking. These commands assume a fresh install and default Codex paths. Keep any existing local edits before switching methods.

```sh
(
  set -e
  git clone https://github.com/viamindev/cgPilot.git "$HOME/developer/cgPilot"
  cd "$HOME/developer/cgPilot"
  skill="$HOME/.agents/skills/cgpilot"
  scout="$HOME/.codex/agents/cgpilot/cgpilot_scout.toml"
  for path in "$skill" "$HOME/.codex/skills/cgpilot" "$scout" "$HOME/.codex/agents/cgpilot_scout.toml"
  do
    if [ -e "$path" ] || [ -L "$path" ]; then
      echo "Already installed at $path. Review your existing installation first."
      exit 1
    fi
  done
  mkdir -p "$HOME/.agents/skills" "$HOME/.codex/agents/cgpilot"
  ln -s "$PWD/skills/cgpilot" "$skill"
  ln -s "$PWD/agents/cgpilot_scout.toml" "$scout"
)
```

To update, review incoming changes, run `git pull --ff-only` inside the clone and open a fresh Codex session. Both links point at the checkout, so local edits also affect your next session. To pin a reviewed revision in a clean checkout, use `git switch --detach <commit-sha>`. Switch back with `git switch main`.

[Scout](agents/cgpilot_scout.toml) can research an asset or critique an existing frame while the lead works. Ask for parallel research when useful. Only the lead should edit the scene. The read-only role is an instruction. [Codex controls the permissions inherited by subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents).

## Try a shot

```text
$cgpilot Plan a six-second street exterior at blue hour. A cyclist
passes a closed bakery and a light comes on upstairs. I want a sense
of being watched. My laptop has 8 GB of memory. Give me two camera
options and recommend one. Stay in planning mode.
```

[See a worked example](docs/street-at-dusk.md) with a camera choice, light cues and one inexpensive check. You can speak your own language. Briefs, production notes and lessons stay in English.

| Task | What to expect | Tools needed |
| --- | --- | --- |
| [Plan a shot](skills/cgpilot/references/interview.md) | A short interview, a recommendation at key choices and a brief | Codex |
| [Find materials and geometry](skills/cgpilot/references/assets.md) | Separate searches for PBR maps and existing models. Check licenses, scale, silhouette and moving parts before adapting or building. | Python 3 for local helpers. Online Poly Haven requests also need `curl` and explicit network access. |
| [Build or edit](skills/cgpilot/references/production.md) | Editable geometry, contact checks and preview choices suited to the hardware | Blender and an authorized way for Codex to run Blender Python, such as a configured Blender MCP connection or local CLI |
| [Review motion](skills/cgpilot/references/review.md) | One working scene, one rotating backup and matched A/B stills and clips in `Previews/v003/` | Solid capture needs a graphics context. Optional MP4 encoding needs FFmpeg with libx264 and ffprobe. |

This repository supplies instructions and Python helpers. Set up Blender access separately. The [video helper](skills/cgpilot/scripts/preview.py) accepts captured frames. A Solid preview can establish timing and contact. Check final reflections under shaded lighting.

## Memory and privacy

The public skill collects [reusable production methods](skills/cgpilot/references/method.md) through reviewed changes. Personal experience stays separate.

| Record | Where it lives | What moves between devices |
| --- | --- | --- |
| General techniques | This repository | Skill updates through Git |
| Preferences, personal lessons and open questions | `~/Documents/Codex/cgPilot/Experience.md` | Only this journal, if you opt in |
| Shot history and decisions | Local project notes or the working scene | Nothing through journal sync |

### Optional journal sync

Local by default. To share the journal across your own devices, create a dedicated **private** GitHub repository and sign in to [GitHub CLI](https://cli.github.com/) on each machine. Anyone with access to that repository can read the journal and its history. Keep project details and credentials out of it.

From the installed folder containing `SKILL.md`, replace `OWNER/REPO` with that private repository.

```sh
python3 scripts/journal.py connect OWNER/REPO
python3 scripts/journal.py pull
```

On the first device with an existing journal, review it and run `python3 scripts/journal.py push` to seed the repository. On other devices the pull retrieves the journal. Once enabled, cgPilot checks before starting or resuming a project and uploads reviewed changes at handoff. There is no background process. Conflicting edits stop sync and preserve both versions. See [conflict recovery and disconnection](skills/cgpilot/references/handoff.md#optional-private-journal-sync).

### Assets

- Asset search starts locally. The [asset helper](skills/cgpilot/scripts/assets.py) contacts [Poly Haven](https://polyhaven.com/our-api) only with `--online`. Downloads default to 1K and a 64 MiB limit per bundle. Use `BLENDER_ASSET_POOL` to choose a shared local library.
- The [MIT license](LICENSE) covers cgPilot. External assets retain their own terms. Check each source and preserve required credits. No model or texture packs are bundled.

## Contribute

[Report an issue](https://github.com/viamindev/cgPilot/issues) with a minimal prompt, expected behavior, actual result and relevant tool versions. Remove private names, paths and source material. For changes, run the [helper tests and review prompts](tests/README.md).
