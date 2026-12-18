# cgPilot production guide

[README](../README.md) · [Install](#install) · [Stages](#stages-and-subagents) · [Workflow](#workflow) · [Projects](#new-projects) · [Privacy](#memory-and-privacy) · [Assets](#assets) · [Licenses](#tools-and-licenses)

## Agents

| Role | Codex | Claude Code |
| --- | --- | --- |
| Lead | `$cgpilot` · GPT-6.3 Astra with `persistent` effort (recommended) | `/cgpilot` · Opus, medium or high |
| Model review | `cgpilot_reviewer` · Astra, medium | `cgpilot-reviewer` · Opus, low |
| [Anatomy review](../skills/cgpilot/references/team.md#anatomy-review) | `cgpilot_anatomy_reviewer` · Astra, high | `cgpilot-anatomy-reviewer` · Opus, high |
| Asset search | `cgpilot_scout` | `cgpilot-scout` · Sonnet, medium |
| [Stage gate audit](../skills/cgpilot/references/team.md#gatekeeper) | `cgpilot_gatekeeper` · Astra, medium | `cgpilot-gatekeeper` · Sonnet, medium |

Choose one install method per client. See the [model guide](../skills/cgpilot/references/models.md) for session commands, task-specific settings and provider differences. No global model settings are changed.

## Install

### Quick start in Codex

Paste this into Codex with the [skill installer](https://learn.chatgpt.com/docs/build-skills) available. This installs the core skill. Independent review can use a permitted helper with the supplied [brief](../skills/cgpilot/references/team.md#independent-review). The checkout below adds dedicated roles.

```text
$skill-installer install https://github.com/viamindev/cgPilot/tree/main/skills/cgpilot
```

### From a checkout with all four roles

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
  gatekeeper="$HOME/.codex/agents/cgpilot/cgpilot_gatekeeper.toml"
  for path in "$skill" "$HOME/.codex/skills/cgpilot" "$scout" "$reviewer" "$anatomy" "$gatekeeper" \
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
  ln -s "$PWD/agents/cgpilot_gatekeeper.toml" "$gatekeeper"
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
  gatekeeper="$HOME/.claude/agents/cgpilot-gatekeeper.md"
  for path in "$skill" "$scout" "$reviewer" "$anatomy" "$gatekeeper"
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
  ln -s "$PWD/agents/cgpilot-gatekeeper.md" "$gatekeeper"
)
```

For an existing checkout, add only missing role links using the paths above. Where the host requires regular files, copy the corresponding profile and refresh the copy after updates.

To try cgPilot for one Claude Code session without personal links, use `claude --plugin-dir "$HOME/developer/cgPilot"`. The [plugin name](https://code.claude.com/docs/en/plugins/manifest-reference) comes from the folder. With this checkout, use `/cgPilot:cgpilot`, `cgPilot:cgpilot-reviewer`, `cgPilot:cgpilot-anatomy-reviewer`, `cgPilot:cgpilot-gatekeeper` and `cgPilot:cgpilot-scout`.

Start a fresh session. Both linked installations read from the same checkout. Review incoming changes and update with `git pull --ff-only`. To pin a reviewed revision in a clean checkout, use `git switch --detach <commit-sha>`. Switch back with `git switch main`.

## Stages and subagents

The lead runs production as eight gated stages and edits alone. Helpers never touch the scene. Each stage closes only when independent helpers have judged the evidence and [stage.py](../skills/cgpilot/scripts/stage.py) accepts the gate.

```text
Brief → Layout → Models ─┬→ Lookdev ──────────────┐
                         └→ Rig → Animation → Finish → Final review
```

| Stage | Lead builds | Reviewed by |
| --- | --- | --- |
| Brief | Interview, references, which stages apply | Artist |
| Layout | Camera, proxies, beats, element list | Reviewer, then artist |
| Models | Sourced and modeled geometry, rough light, locked topology | Reviewer: completeness blind, then each hero model |
| Lookdev | Materials and final light | Reviewer: light and materials separately |
| Rig | Controls, joint limits, skin weights, range of motion | Anatomy Reviewer, or Reviewer for mechanical rigs |
| Animation | Blocking to final motion against timed reference | Anatomy Reviewer and Reviewer |
| Finish | Render, comp, edit, sound | Reviewer on matched frames |
| Final review | The whole piece at delivery speed | Reviewer, Anatomy Reviewer, artist |

Every gate runs the same loop:

1. `stage.py plan` fixes the evidence list. Heroes get the same six angles and a wireframe whether they flatter the work or not, so the lead cannot pick only good views.
2. Reviewers see the brief and evidence first and the build list only afterwards. They end with `KEEP`, `FIX` or `NEEDS EVIDENCE` lines that the script reads.
3. The lead fixes up to three findings per round. After three rounds the artist decides: continue, accept waivers or reopen an earlier stage.
4. The Gatekeeper audits the process: every planned file present, the right roles, a decision per hero, earlier findings rechecked, no work from a later stage. It returns `VERDICT | PASS` or `BLOCK`.
5. `stage.py pass` refuses until evidence, decisions and the PASS verdict are all on disk. Brief, Layout and Final review also need the artist.

A failed check in a later stage goes back to the stage that owns its cause. `stage.py reopen` marks every dependent stage stale, so a topology fix reopens Lookdev and Rig while a material fix leaves Rig and Animation valid. See [stage gates](../skills/cgpilot/references/gates.md) for the commands.

Codex and Claude Code run the same stages. Codex uses the `.toml` roles with a read-only sandbox. Claude Code uses the `.md` roles limited to reading files. In both, the lead captures evidence through Blender MCP and helpers read the saved files. The helpers judge only what the files show, so a missing view becomes `NEEDS EVIDENCE` rather than a guess.

## Workflow

Keep existing native files and the artist's choice of software. Editing requires a working MCP connection to [Blender](../skills/cgpilot/references/blender.md) or the [Craft application](../skills/cgpilot/references/craft.md#mcp-connection). Check the active document before editing. Planning and critique can use supplied material alone.

Try the [six-second street brief](street-at-dusk.md) in your own language. Briefs, decisions and experience entries stay in English.

- [Plan the brief](../skills/cgpilot/references/interview.md), choose [camera and light](../skills/cgpilot/references/cinematography.md) and compare [cuts](../skills/cgpilot/references/sequence.md) at the same runtime.
- [Reuse the MCP session](../skills/cgpilot/references/method.md#mcp-sessions-and-batches) for related commands. Try a visual change in one revealing frame before applying it across shots.
- [Check the shared library and project](../skills/cgpilot/references/assets.md#source-order) first. Where permitted, [Scout](../skills/cgpilot/references/team.md#sourcing-assignment) searches for missing assets while the lead prepares the scene. One lead edits.
- [Review important models](../skills/cgpilot/references/review.md#independent-model-review) in context and [surfaces in a production still](../skills/cgpilot/references/review.md#standalone-asset-stills). Revisit affected uses and regressions on later passes.
- [Study matching movement](../skills/cgpilot/references/production.md#motion-references) before animating people or animals. [Anatomy Reviewer](../skills/cgpilot/references/team.md#anatomy-review) checks timing, joint limits, deformation and contact. The lead corrects and resubmits the affected interval.
- Check [weight and inertia](../skills/cgpilot/references/production.md#weight-and-inertia), share a [render quality target](../skills/cgpilot/references/rendering.md) and [carry sound across cuts](../skills/cgpilot/references/craft.md#soundcraft).
- [Preview motion and composition](../skills/cgpilot/references/review.md#shot-previews) in the viewport. For new shots and major look changes, also check one beauty frame in the final renderer.
- Use [Blender's native workflow](../skills/cgpilot/references/blender.md) for saves and capture. The optional viewport encoder requires FFmpeg with libx264 and ffprobe.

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

[PROJECT.md](../skills/cgpilot/assets/PROJECT.md) holds working paths, decisions and handoff notes. The [layout guide](../skills/cgpilot/references/layout.md) covers relative links, optional folders and existing projects. Keep one native master per editable scene. Publish one number per review, including A/B variants. Initialization never opens the scene application.

For [independent shots](../skills/cgpilot/references/layout.md#multiple-shots), organize by section, then shot ID. The first command below prepares two shots for rendering and [compositing](../skills/cgpilot/references/layout.md#render-and-compositing-handoff). The second adds a cache and scripts for one shot. Assets, review numbering and the project record stay shared.

```sh
python3 skills/cgpilot/scripts/project.py shot "$HOME/Projects/BlueHour" SH010 SH020 --include Renders Comp
python3 skills/cgpilot/scripts/project.py shot "$HOME/Projects/BlueHour" SH020 --include Cache Scripts
```

| Project section | Example after production starts |
| --- | --- |
| Native work | `Scenes/SH010/Workshop.<native-extension>` |
| One review across shots | `Previews/SH010/v003/Stills/`, `Previews/SH020/v003/Shots/` |
| Render sources | `Renders/SH010/Beauty/v002/`, `Renders/SH010/Passes/v002/` |
| [EffectCraft master](../skills/cgpilot/references/craft.md#effectcraft) | `Comp/MASTER_COMP.ecproj` holds the edit, shots and composition versions. |
| Shot media and exports | `Comp/SH010/` with `Projects/`, `Media/`, `Precomps/` and `Output/` |
| Audio when needed | Sessions in `Audio/SH010/`, mixes in `Assets/Audio/SH010/`. Use `Edits/` in place of the shot ID for shared cuts. |

Setup preserves existing files and creates no versions or media. Use [`review(scope="shared")`](../skills/cgpilot/references/review.md#one-version-per-shared-review) for `Previews/v###/` or `review(scope="shots")` for `Previews/<ID>/v###/`. Unknown shot IDs stop the batch.

## Memory and privacy

The public skill collects [reusable production methods](../skills/cgpilot/references/method.md) through reviewed changes. Personal experience stays separate.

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

On the first device with an existing journal, review it and run `python3 scripts/journal.py push` to seed the repository. On other devices the pull retrieves the journal. Once enabled, cgPilot checks before starting or resuming a project and uploads reviewed changes at handoff. There is no background process. Conflicting edits stop sync and preserve both versions. See [conflict recovery and disconnection](../skills/cgpilot/references/handoff.md#optional-private-journal-sync).

## Assets

Prefer free assets cleared for commercial work. Reuse approved files, then check [free Fab models](https://www.fab.com/search?is_free=1) and Quixel scans. The [helper](../skills/cgpilot/scripts/assets.py) searches local files and [Poly Haven](https://polyhaven.com/our-api) with optional network access. No asset packs ship with cgPilot.

Restricted assets remain useful within their permitted scope. Flag noncommercial or unclear terms in the conversation and credits. A license can allow a rendered advertisement while forbidding delivery of the underlying model. [Track both decisions](../skills/cgpilot/references/rights.md) and identify any replacement or client license needed.

## Tools and licenses

| Stage | Tool | Software license |
| --- | --- | --- |
| 3D, animation and rendering | [Blender](https://www.blender.org/) | [GNU GPL](https://www.blender.org/about/) |
| Compositing, VFX and motion graphics | [EffectCraft](https://getartcraft.dev/apps/effectcraft) | [MIT or Apache-2.0](https://github.com/storytold/effectcraft#license-and-credits) |
| Editing and continuity | [FilmCraft](https://getartcraft.dev/apps/filmcraft) | [MIT or Apache-2.0](https://github.com/storytold/filmcraft#license-and-credits) |
| Sound design and mixing | [SoundCraft](https://getartcraft.dev/apps/soundcraft) | [MIT or Apache-2.0](https://github.com/storytold/soundcraft#license-and-credits) |
| Automation, timing and signal processing | Python and optional NumPy | [PSF](https://docs.python.org/3/license.html) · [NumPy BSD](https://numpy.org/doc/stable/license.html) |
| Encoding and media checks | FFmpeg and ffprobe | [LGPL or GPL, depending on build](https://ffmpeg.org/legal.html) |

**What “free” covers.** cgPilot is [MIT licensed](../LICENSE). AI clients, models and hosted services have their own terms and may cost money. Each external asset needs its own [rights check](../skills/cgpilot/references/rights.md), including commercial use and delivery of source files.

## Contribute

[Report an issue](https://github.com/viamindev/cgPilot/issues) with a minimal prompt, expected behavior, actual result and relevant tool versions. Remove private names, paths and source material. For changes, run the [helper tests and review prompts](../tests/README.md). [View CI results](https://github.com/viamindev/cgPilot/actions/workflows/check.yml).
