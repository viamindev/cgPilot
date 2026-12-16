# cgPilot

[![Check cgPilot](https://github.com/viamindev/cgPilot/actions/workflows/check.yml/badge.svg)](https://github.com/viamindev/cgPilot/actions/workflows/check.yml) · [Install](#install) · [Models](skills/cgpilot/references/models.md) · [Project layout](skills/cgpilot/references/layout.md) · [MIT](LICENSE)

**Art direction and production for computer graphics, in Codex and Claude Code.** Describe what the audience should feel. cgPilot helps frame the shot, source materials and models, organize dependencies, animate and critique the result.

Work in the application your project uses. Blender is the first choice for a new 3D scene when you have no preference. The creative workflow also covers motion graphics and compositing. Editing requires a compatible connection, scripting interface or file workflow for the chosen application. Planning and review work from supplied material.

> **Artist** — The wet street looks good, but everyone misses the person in the doorway. What would you try first? Just talk me through it.
>
> **Example reply** — I'd keep the camera locked and break up the brightest reflection where it crosses the foreground. Leave a shorter streak under the doorway to lead the eye back. If the person still disappears at thumbnail size, try a narrow edge light on the shoulder. Test the reflection first so we know which change helped.

## Install

| Client | Invoke | Suggested lead | Optional Scout |
| --- | --- | --- | --- |
| Codex | `$cgpilot` | GPT-6.3 Astra, high or above | `cgpilot_scout` |
| Claude Code | `/cgpilot` | Opus 5.5, medium or high | `cgpilot-scout` with Sonnet, medium |

Choose one install method per client. See the [model guide](skills/cgpilot/references/models.md) for session commands, task-specific settings and provider differences. No global model settings are changed.

### Quick start in Codex

Paste this into Codex with the [skill installer](https://learn.chatgpt.com/docs/build-skills) available. This installs the core skill for solo use.

```text
$skill-installer install https://github.com/viamindev/cgPilot/tree/main/skills/cgpilot
```

### From a checkout with Scout

Clone once on macOS or Linux. Review the files, then use the sections for your clients. These commands assume fresh installs and default home paths. If a target already exists, preserve local edits and reconcile the existing installation first.

```sh
git clone https://github.com/viamindev/cgPilot.git "$HOME/developer/cgPilot"
```

**Codex** uses a [skill](https://learn.chatgpt.com/docs/build-skills) and a [custom agent](https://learn.chatgpt.com/docs/agent-configuration/subagents).

```sh
(
  set -e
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

**Claude Code** reads the same [skill](https://code.claude.com/docs/en/skills) with a Markdown [subagent](https://code.claude.com/docs/en/sub-agents).

```sh
(
  set -e
  cd "$HOME/developer/cgPilot"
  skill="$HOME/.claude/skills/cgpilot"
  scout="$HOME/.claude/agents/cgpilot-scout.md"
  for path in "$skill" "$scout"
  do
    if [ -e "$path" ] || [ -L "$path" ]; then
      echo "Already installed at $path. Review your existing installation first."
      exit 1
    fi
  done
  mkdir -p "$HOME/.claude/skills" "$HOME/.claude/agents"
  ln -s "$PWD/skills/cgpilot" "$skill"
  ln -s "$PWD/agents/cgpilot-scout.md" "$scout"
)
```

To try cgPilot for one Claude Code session without personal links, use `claude --plugin-dir "$HOME/developer/cgPilot"`. The [plugin name](https://code.claude.com/docs/en/plugins/manifest-reference) comes from the folder. With this checkout, use `/cgPilot:cgpilot` and `cgPilot:cgpilot-scout`.

Start a fresh session. Both linked installations read from the same checkout. Review incoming changes and update with `git pull --ff-only`. To pin a reviewed revision in a clean checkout, use `git switch --detach <commit-sha>`. Switch back with `git switch main`.

## Try a shot

After the invocation for your client, try this brief.

```text
Plan a six-second street exterior at blue hour. A cyclist passes a
closed bakery and a light comes on upstairs. I want a sense of being
watched. My laptop has 8 GB of memory. Give me two camera options
and recommend one. Stay in planning mode.
```

[See a worked example](docs/street-at-dusk.md). You can speak your own language. Briefs, decisions and experience entries stay in English.

- **Plan and direct.** Start with a [short interview](skills/cgpilot/references/interview.md). Compare [camera and light](skills/cgpilot/references/cinematography.md) at the choices that affect the shot.
- **Plan the edit.** Ask “How many shots do we need, and what connects them?” Compare two or three rhythms at the same running time. The [sequence plan](skills/cgpilot/references/sequence.md) maps the chosen cut from one shot to the next and identifies which joins to revisit after a change. [See the six-second example](docs/street-at-dusk.md#choosing-an-edit).
- **Source before modeling.** Check [PBR sets and existing models](skills/cgpilot/references/assets.md) independently. Verify licenses, scale, silhouette and moving parts. [Scout](skills/cgpilot/references/team.md) can research in parallel. One lead edits the scene.
- **Produce and review.** [Batch changes](skills/cgpilot/references/production.md), check the right frames and keep approvals together. The [Blender guide](skills/cgpilot/references/blender.md) covers native saves and Solid capture. Use the host's own tools elsewhere. The optional encoder accepts RGBA8 frames and requires FFmpeg with libx264 and ffprobe.

## New projects

From the checkout, initialize an approved new project with Python 3. Use your own destination.

```sh
python3 skills/cgpilot/scripts/project.py init "$HOME/Projects/BlueHour"
```

```text
BlueHour/
  PROJECT.md
  Scenes/
  Assets/
  Previews/
```

[PROJECT.md](skills/cgpilot/assets/PROJECT.md) holds working paths, decisions and handoff notes. The [layout guide](skills/cgpilot/references/layout.md) covers relative links, optional folders and existing projects. Keep one native master and one version per review, with matching A/B alternatives under `Previews/v003/Stills/` and `Previews/v003/Shots/`. Initialization never opens the scene application.

## Memory and privacy

The public skill collects [reusable production methods](skills/cgpilot/references/method.md) through reviewed changes. Personal experience stays separate.

| Record | Where it lives | What moves between devices |
| --- | --- | --- |
| General techniques | This repository | Skill updates through Git |
| Preferences, personal lessons and open questions | `~/Documents/Codex/cgPilot/Experience.md` | Only this journal, if you opt in |
| Shot history and decisions | Local project notes or the working scene | Nothing through journal sync |

### Optional journal sync

The default journal path is `~/Documents/Codex/cgPilot/Experience.md` for compatibility across both clients. Use private records only in clients authorized to read them. Local by default. To share the journal across your own devices, create a dedicated **private** GitHub repository and sign in to [GitHub CLI](https://cli.github.com/) on each machine. Anyone with access to that repository can read the journal and its history. Keep project details and credentials out of it.

From the installed folder containing `SKILL.md`, replace `OWNER/REPO` with that private repository.

```sh
python3 scripts/journal.py connect OWNER/REPO
python3 scripts/journal.py pull
```

On the first device with an existing journal, review it and run `python3 scripts/journal.py push` to seed the repository. On other devices the pull retrieves the journal. Once enabled, cgPilot checks before starting or resuming a project and uploads reviewed changes at handoff. There is no background process. Conflicting edits stop sync and preserve both versions. See [conflict recovery and disconnection](skills/cgpilot/references/handoff.md#optional-private-journal-sync).

### Assets

- Asset search starts locally. The [asset helper](skills/cgpilot/scripts/assets.py) contacts [Poly Haven](https://polyhaven.com/our-api) only with `--online`. Downloads default to 1K and a 64 MiB limit per bundle. Use `CGPILOT_ASSET_POOL` to choose a shared local library.
- The [MIT license](LICENSE) covers cgPilot. External assets retain their own terms. Check each source and preserve required credits. No model or texture packs are bundled.

## Contribute

[Report an issue](https://github.com/viamindev/cgPilot/issues) with a minimal prompt, expected behavior, actual result and relevant tool versions. Remove private names, paths and source material. For changes, run the [helper tests and review prompts](tests/README.md).
