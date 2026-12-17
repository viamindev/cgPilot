# cgPilot

**A fully free and open-source production pipeline for CG, from the first image to the final mix.**

[![Check cgPilot](https://github.com/viamindev/cgPilot/actions/workflows/check.yml/badge.svg)](https://github.com/viamindev/cgPilot/actions/workflows/check.yml) · [Install](#install) · [Models](skills/cgpilot/references/models.md) · [Project layout](skills/cgpilot/references/layout.md) · [MIT](LICENSE)

cgPilot guides art direction and production in Codex and Claude Code. Every default production app and utility is free and open source. Use only the stages a shot needs.

| Stage | Tool | Software license |
| --- | --- | --- |
| Image cleanup, plates and masks | [PhotoCraft](https://getartcraft.dev/apps/photocraft) | [MIT or Apache-2.0](https://github.com/storytold/photocraft#license-and-credits) |
| 3D, animation and rendering | [Blender](https://www.blender.org/) | [GNU GPL](https://www.blender.org/about/) |
| Compositing, VFX and motion graphics | [EffectCraft](https://getartcraft.dev/apps/effectcraft) | [MIT or Apache-2.0](https://github.com/storytold/effectcraft#license-and-credits) |
| Editing and continuity | [FilmCraft](https://getartcraft.dev/apps/filmcraft) | [MIT or Apache-2.0](https://github.com/storytold/filmcraft#license-and-credits) |
| Sound design and mixing | [SoundCraft](https://getartcraft.dev/apps/soundcraft) | [MIT or Apache-2.0](https://github.com/storytold/soundcraft#license-and-credits) |
| Automation, timing and signal processing | Python and optional NumPy | [PSF](https://docs.python.org/3/license.html) · [NumPy BSD](https://numpy.org/doc/stable/license.html) |
| Encoding and media checks | FFmpeg and ffprobe | [LGPL or GPL, depending on build](https://ffmpeg.org/legal.html) |

**What “free” covers.** cgPilot is [MIT licensed](LICENSE). AI clients, models and hosted services have their own terms and may cost money. Each external asset needs its own [rights check](skills/cgpilot/references/rights.md), including commercial use and delivery of source files.

[Workflow](skills/cgpilot/references/craft.md) · [Try a shot](#try-a-shot) · [Source assets](#assets) · [Run checks](tests/README.md)

Keep existing native files and the artist's choice of software. Editing needs a working interface for the installed version. Planning and critique can use supplied material alone.

## Install

| Role | Codex | Claude Code |
| --- | --- | --- |
| Lead | `$cgpilot` · GPT-6.3 Astra with `persistent` effort (recommended) | `/cgpilot` · Opus, medium or high |
| Model review | `cgpilot_reviewer` · Astra, medium | `cgpilot-reviewer` · Opus, low |
| [Anatomy review](skills/cgpilot/references/team.md#anatomy-review) | `cgpilot_anatomy_reviewer` · Astra, high | `cgpilot-anatomy-reviewer` · Opus, high |
| Asset search | `cgpilot_scout` | `cgpilot-scout` · Sonnet, medium |

Choose one install method per client. See the [model guide](skills/cgpilot/references/models.md) for session commands, task-specific settings and provider differences. No global model settings are changed.

### Quick start in Codex

Paste this into Codex with the [skill installer](https://learn.chatgpt.com/docs/build-skills) available. This installs the core skill. Independent review can use a permitted helper with the supplied [brief](skills/cgpilot/references/team.md#independent-review). The checkout below adds dedicated roles.

```text
$skill-installer install https://github.com/viamindev/cgPilot/tree/main/skills/cgpilot
```

### From a checkout with all three roles

Clone once on macOS or Linux. Review the files, then use the sections for your clients. These commands assume fresh installs and default home paths. If a target already exists, preserve local edits and reconcile the existing installation first.

```sh
git clone https://github.com/viamindev/cgPilot.git "$HOME/developer/cgPilot"
```

**Codex** uses a [skill](https://learn.chatgpt.com/docs/build-skills) and three [custom agents](https://learn.chatgpt.com/docs/agent-configuration/subagents).

```sh
(
  set -e
  cd "$HOME/developer/cgPilot"
  skill="$HOME/.agents/skills/cgpilot"
  scout="$HOME/.codex/agents/cgpilot/cgpilot_scout.toml"
  reviewer="$HOME/.codex/agents/cgpilot/cgpilot_reviewer.toml"
  anatomy="$HOME/.codex/agents/cgpilot/cgpilot_anatomy_reviewer.toml"
  for path in "$skill" "$HOME/.codex/skills/cgpilot" "$scout" "$reviewer" "$anatomy" \
      "$HOME/.codex/agents/cgpilot_scout.toml" "$HOME/.codex/agents/cgpilot_reviewer.toml" \
      "$HOME/.codex/agents/cgpilot_anatomy_reviewer.toml"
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
  ln -s "$PWD/agents/cgpilot_anatomy_reviewer.toml" "$anatomy"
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
  anatomy="$HOME/.claude/agents/cgpilot-anatomy-reviewer.md"
  for path in "$skill" "$scout" "$reviewer" "$anatomy"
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
  ln -s "$PWD/agents/cgpilot-anatomy-reviewer.md" "$anatomy"
)
```

For an existing checkout, add only missing role links using the paths above. Where the host requires regular files, copy the corresponding profile and refresh the copy after updates.

To try cgPilot for one Claude Code session without personal links, use `claude --plugin-dir "$HOME/developer/cgPilot"`. The [plugin name](https://code.claude.com/docs/en/plugins/manifest-reference) comes from the folder. With this checkout, use `/cgPilot:cgpilot`, `cgPilot:cgpilot-reviewer`, `cgPilot:cgpilot-anatomy-reviewer` and `cgPilot:cgpilot-scout`.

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

- [Plan the brief](skills/cgpilot/references/interview.md), choose [camera and light](skills/cgpilot/references/cinematography.md) and compare [cuts](skills/cgpilot/references/sequence.md) at the same runtime.
- [Source PBR and models](skills/cgpilot/references/assets.md) before building. [Scout](skills/cgpilot/references/team.md) can research in parallel. One lead edits.
- [Review each important model](skills/cgpilot/references/review.md#independent-model-review). Check geometry in context and [surfaces in a production still](skills/cgpilot/references/review.md#standalone-asset-stills).
- [Study matching movement](skills/cgpilot/references/production.md#motion-references) before animating people or animals. [Anatomy Reviewer](skills/cgpilot/references/team.md#anatomy-review) checks timing, joint limits, deformation and contact. The lead corrects and resubmits the affected interval.
- Check [weight and inertia](skills/cgpilot/references/production.md#weight-and-inertia), share a [render quality target](skills/cgpilot/references/rendering.md) and [carry sound across cuts](skills/cgpilot/references/craft.md#soundcraft).
- [Preview motion and composition](skills/cgpilot/references/review.md#shot-previews) in the viewport. For new shots and major look changes, also check one beauty frame in the final renderer.
- Use [Blender's native workflow](skills/cgpilot/references/blender.md) for saves and capture. The optional viewport encoder requires FFmpeg with libx264 and ffprobe.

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
| Audio when needed | Sessions in `Audio/SH010/`, mixes in `Assets/Audio/SH010/`. Use `Edits/` in place of the shot ID for shared cuts. |

Setup preserves existing files and creates no versions or media. Use [`review(scope="shared")`](skills/cgpilot/references/review.md#one-version-per-shared-review) for `Previews/v###/` or `review(scope="shots")` for `Previews/<ID>/v###/`. Unknown shot IDs stop the batch.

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

## Assets

Prefer free assets cleared for commercial work. Reuse approved files, then check [free Fab models](https://www.fab.com/search?is_free=1) and Quixel scans. The [helper](skills/cgpilot/scripts/assets.py) searches local files and [Poly Haven](https://polyhaven.com/our-api) with optional network access. No asset packs ship with cgPilot.

Restricted assets remain useful within their permitted scope. Flag noncommercial or unclear terms in the conversation and credits. A license can allow a rendered advertisement while forbidding delivery of the underlying model. [Track both decisions](skills/cgpilot/references/rights.md) and identify any replacement or client license needed.

## Contribute

[Report an issue](https://github.com/viamindev/cgPilot/issues) with a minimal prompt, expected behavior, actual result and relevant tool versions. Remove private names, paths and source material. For changes, run the [helper tests and review prompts](tests/README.md).
