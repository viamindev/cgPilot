# cgPilot

[![Check cgPilot](https://github.com/viamindev/cgPilot/actions/workflows/check.yml/badge.svg)](https://github.com/viamindev/cgPilot/actions/workflows/check.yml) · [Install](#install) · [Models](skills/cgpilot/references/models.md) · [Project layout](skills/cgpilot/references/layout.md) · [MIT](LICENSE)

**Art direction and production for computer graphics, in Codex and Claude Code.** Describe what the audience should feel. cgPilot helps frame the shot, source materials and models, organize dependencies, animate and critique the result.

Work in the application your project uses. Blender is the first choice for a new 3D scene when you have no preference. The creative workflow also covers motion graphics and compositing. Editing requires a compatible connection, scripting interface or file workflow for the chosen application. Planning and review work from supplied material.

> **Artist** — The wet street looks good, but everyone misses the person in the doorway. What would you try first? Just talk me through it.
>
> **Example reply** — I'd keep the camera locked and break up the brightest reflection where it crosses the foreground. Leave a shorter streak under the doorway to lead the eye back. If the person still disappears at thumbnail size, try a narrow edge light on the shoulder. Test the reflection first so we know which change helped.

## Install

| Client | Invoke | Suggested lead | Model reviewer | Asset search |
| --- | --- | --- | --- | --- |
| Codex | `$cgpilot` | GPT-6.3 Astra, high or above | `cgpilot_reviewer` · Astra, medium | `cgpilot_scout` |
| Claude Code | `/cgpilot` | Opus, medium or high | `cgpilot-reviewer` · Opus, low | `cgpilot-scout` · Sonnet, medium |

Choose one install method per client. See the [model guide](skills/cgpilot/references/models.md) for session commands, task-specific settings and provider differences. No global model settings are changed.

### Quick start in Codex

Paste this into Codex with the [skill installer](https://learn.chatgpt.com/docs/build-skills) available. This installs the core skill. Independent review can use a permitted helper with the supplied [brief](skills/cgpilot/references/team.md#independent-review). The checkout below adds dedicated roles.

```text
$skill-installer install https://github.com/viamindev/cgPilot/tree/main/skills/cgpilot
```

### From a checkout with Reviewer and Scout

Clone once on macOS or Linux. Review the files, then use the sections for your clients. These commands assume fresh installs and default home paths. If a target already exists, preserve local edits and reconcile the existing installation first.

```sh
git clone https://github.com/viamindev/cgPilot.git "$HOME/developer/cgPilot"
```

**Codex** uses a [skill](https://learn.chatgpt.com/docs/build-skills) and two [custom agents](https://learn.chatgpt.com/docs/agent-configuration/subagents).

```sh
(
  set -e
  cd "$HOME/developer/cgPilot"
  skill="$HOME/.agents/skills/cgpilot"
  scout="$HOME/.codex/agents/cgpilot/cgpilot_scout.toml"
  reviewer="$HOME/.codex/agents/cgpilot/cgpilot_reviewer.toml"
  for path in "$skill" "$HOME/.codex/skills/cgpilot" "$scout" "$reviewer" "$HOME/.codex/agents/cgpilot_scout.toml" "$HOME/.codex/agents/cgpilot_reviewer.toml"
  do
    if [ -e "$path" ] || [ -L "$path" ]; then
      echo "Already installed at $path. Review your existing installation first."
      exit 1
    fi
  done
  mkdir -p "$HOME/.agents/skills" "$HOME/.codex/agents/cgpilot"
  ln -s "$PWD/skills/cgpilot" "$skill"
  ln -s "$PWD/agents/cgpilot_scout.toml" "$scout"
  ln -s "$PWD/agents/cgpilot_reviewer.toml" "$reviewer"
)
```

**Claude Code** reads the same [skill](https://code.claude.com/docs/en/skills) with Markdown [subagents](https://code.claude.com/docs/en/sub-agents).

```sh
(
  set -e
  cd "$HOME/developer/cgPilot"
  skill="$HOME/.claude/skills/cgpilot"
  scout="$HOME/.claude/agents/cgpilot-scout.md"
  reviewer="$HOME/.claude/agents/cgpilot-reviewer.md"
  for path in "$skill" "$scout" "$reviewer"
  do
    if [ -e "$path" ] || [ -L "$path" ]; then
      echo "Already installed at $path. Review your existing installation first."
      exit 1
    fi
  done
  mkdir -p "$HOME/.claude/skills" "$HOME/.claude/agents"
  ln -s "$PWD/skills/cgpilot" "$skill"
  ln -s "$PWD/agents/cgpilot-scout.md" "$scout"
  ln -s "$PWD/agents/cgpilot-reviewer.md" "$reviewer"
)
```

If Scout is already installed from this checkout, add only the missing reviewer link for your client. Where the host requires regular files, copy the corresponding profile and refresh the copy after updates.

To try cgPilot for one Claude Code session without personal links, use `claude --plugin-dir "$HOME/developer/cgPilot"`. The [plugin name](https://code.claude.com/docs/en/plugins/manifest-reference) comes from the folder. With this checkout, use `/cgPilot:cgpilot`, `cgPilot:cgpilot-reviewer` and `cgPilot:cgpilot-scout`.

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
- **Source before modeling.** Reuse approved assets. Search [free models on Fab](https://www.fab.com/search?is_free=1) first for new geometry, starting with [Quixel Megascans](https://www.fab.com/sellers/Quixel%20Megascans?is_free=1) for scans. Check [PBR maps and geometry](skills/cgpilot/references/assets.md) independently. Verify price, license, source formats, scale, silhouette and moving parts. [Scout](skills/cgpilot/references/team.md) can research in parallel. One lead edits the scene.
- **Review important models.** Every model that shapes the composition gets an [independent decision](skills/cgpilot/references/review.md#independent-model-review). Reviewer scores visible quality, identifies the evidence and rechecks corrections before dependent work proceeds. Related models can share a review. Artist approvals remain separate.
- **Inspect surfaces.** Use a [final-quality render](skills/cgpilot/references/review.md#standalone-asset-stills) for individual assets. Check scale, texture direction, relief and reflections. A lightweight movie can still cover timing and staging. Respect render restrictions and label unverified materials.
- **Check weight and inertia.** Compare what moves with the support and what moves freely during an acceleration, impact or stop. The [motion guide](skills/cgpilot/references/production.md#weight-and-inertia) includes a small Python helper for estimating mass, center of mass, weight and rotational inertia, and measuring the response in an animation.
- **Match render quality across shots.** Set one [quality target](skills/cgpilot/references/rendering.md) per project. Choose native sampling, scheduling and reconstruction controls for each application and renderer. Check the effective settings before queueing each shot. A read-only helper compares native values. The [Cycles adapter](skills/cgpilot/references/blender.md#cycles-quality-profile) can also apply a balanced starting profile in memory.
- **Produce and deliver.** [Batch changes](skills/cgpilot/references/production.md) and keep approvals together. The [Blender guide](skills/cgpilot/references/blender.md) covers native saves, asset renders and Solid capture. Use the host's own tools elsewhere. The optional encoder accepts RGBA8 frames and requires FFmpeg with libx264 and ffprobe.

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

[PROJECT.md](skills/cgpilot/assets/PROJECT.md) holds working paths, decisions and handoff notes. The [layout guide](skills/cgpilot/references/layout.md) covers relative links, optional folders and existing projects. Keep one native master per editable scene. Publish one number per review, including A/B variants. Initialization never opens the scene application.

For [independent shots](skills/cgpilot/references/layout.md#multiple-shots), organize by section, then shot ID. The first command below prepares two shots for rendering and [compositing](skills/cgpilot/references/layout.md#render-and-compositing-handoff). The second adds a cache and scripts for one shot. Assets, review numbering and the project record stay shared.

```sh
python3 skills/cgpilot/scripts/project.py shot "$HOME/Projects/BlueHour" SH010 SH020 --include Renders Comp
python3 skills/cgpilot/scripts/project.py shot "$HOME/Projects/BlueHour" SH020 --include Cache Scripts
```

| Project section | Example after production starts |
| --- | --- |
| Native work | `Scenes/SH010/Workshop.<native-extension>` |
| One review across shots | `Previews/SH010/v003/Stills/`, `Previews/SH020/v003/Shots/` |
| Render sources | `Renders/SH010/Beauty/v002/`, `Renders/SH010/Passes/v002/` |
| Compositing | `Comp/SH010/` with `Projects/`, `Media/`, `Precomps/` and `Output/` |

The commands preserve existing files and create no empty versions, media or native projects. A project with a single shared master can continue to use `Previews/v###/`.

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

- The agent checks Fab through its public catalog. The [asset helper](skills/cgpilot/scripts/assets.py) searches local files and contacts [Poly Haven](https://polyhaven.com/our-api) only with `--online`. Its downloads default to 1K and a 64 MiB limit per bundle. Use `CGPILOT_ASSET_POOL` to choose a shared local library.
- The [MIT license](LICENSE) covers cgPilot. External assets retain their own terms. Check each source and preserve required credits. No model or texture packs are bundled.

## Contribute

[Report an issue](https://github.com/viamindev/cgPilot/issues) with a minimal prompt, expected behavior, actual result and relevant tool versions. Remove private names, paths and source material. For changes, run the [helper tests and review prompts](tests/README.md).
