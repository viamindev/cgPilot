# Stages and subagents

[README](../README.md) · [Install](install.md) · [How gates work](#every-gate-runs-the-same-loop) · [What each stage draws on](#what-each-stage-draws-on) · [Example](#example-a-models-gate)

Eight steps share four audits. Direction pairs Brief and Layout, Visual pairs Models and Lookdev, Motion pairs Rig and Animation, Delivery pairs Finish and Final. Only the lead edits. [stage.py](../skills/cgpilot/scripts/stage.py) marks the last active step of each group for audit.

```text
Brief → Layout → Models ─┬→ Lookdev ──────────────┐
                         └→ Rig → Animation → Finish → Final review
```

| Stage | Lead builds | Reviewed by |
| --- | --- | --- |
| Brief | Interview, references, which stages apply | Artist with Layout |
| Layout | References, then camera, proxies, beats, element list | Reviewer: the reference, then the frame, lit on proxies. Then artist |
| Models | References per hero, then sourced and modeled geometry in rough final light, locked topology | Reviewer: the reference, completeness blind, the whole frame, then each hero and zone against its reference |
| Lookdev | Material and light references, then materials and final light | Reviewer: the reference, then the frame, light, materials and zones separately |
| Rig | Sourced ranges and travel, then controls, joint limits, pivots, skin weights, range of motion | Motion Reviewer: the reference, then bodies and mechanisms |
| Animation | Motion reference, load transfer, inertia and [surface checks](../skills/cgpilot/references/motion/validation.md#motion-evidence) from blocking to final motion | Motion Reviewer: the reference, then motion. Reviewer: framing |
| Finish | Grade target and sound references, then render, comp, edit, sound | Reviewer: the reference, then matched frames |
| Final review | The whole piece at delivery speed against the brief references | Reviewer, Motion Reviewer, artist |

## Every gate runs the same loop

1. [References come first](../skills/cgpilot/references/gates.md#references-first). The lead gathers real references for the stage and builds only after the reviewer keeps them. Every build step needs that `KEEP | reference` line.
2. `stage.py plan` fixes the evidence list. Heroes get the same six angles and a wireframe whether they flatter the work or not, so the lead cannot pick only good views.
3. The shot is lit from Layout on. A look frame in the final renderer sits beside the reference at Layout and Models, so a weak image shows up in the first hour. Sky, ground and other noticeable [zones](../skills/cgpilot/references/gates.md#zones) get their own crops.
4. Reviewers see the brief and evidence first and the build list only afterwards. They end with `KEEP`, `FIX` or `NEEDS EVIDENCE` lines that the script reads.
5. The [quality floor](../skills/cgpilot/references/gates.md#quality-floor) is 7/10 for the whole frame, heroes, zones, light and materials. The script refuses lower or missing scores and blank or undersized captures. Only the artist can waive that.
6. Recheck the affected views. After two rounds carry only a repeated cosmetic `MINOR` from the same role with identical text. Escalate unresolved blockers to the artist.
7. `stage.py audit` writes the mechanical facts to `audit.md`. The Gatekeeper starts from it and audits the process: every planned file present, the right roles, a decision per hero, earlier findings rechecked, no work from a later stage. It returns `VERDICT | PASS` or `BLOCK`. Changing evidence or reviews afterwards voids the verdict.
8. Run `stage.py pass` for each step. The marked steps need the group verdict. Layout and Final also need artist approval. Finish needs it before the full render, recorded with `stage.py approve`.

In Animation, run `stage.py motion "$ROOT" walk` before sharing diagnostics. Save the first impression in the printed `first-look-<digest>.md` beside reviews and rerun for the focused check. This note grants no approval. Refresh it for new footage. Use `motion --help` for other subjects.

A failed check in a later stage goes back to the stage that owns its cause. `stage.py reopen` marks every dependent stage stale, so a topology fix reopens Lookdev and Rig while a material fix leaves Rig and Animation valid. The skill's [gate reference](../skills/cgpilot/references/gates.md) lists every command.

Codex and Claude Code run the same stages. Codex uses the `.toml` roles with a read-only sandbox. Claude Code uses the `.md` roles limited to reading files. In both, the lead captures evidence through Blender MCP and helpers read the saved files. The helpers judge only what the files show, so a missing view becomes `NEEDS EVIDENCE` rather than a guess.

## What each stage draws on

Editing requires a working MCP connection to [Blender](../skills/cgpilot/references/blender.md) or the [Craft application](../skills/cgpilot/references/craft.md#mcp-connection). The lead [reuses one MCP session](../skills/cgpilot/references/method.md#mcp-sessions-and-batches) and tries a change in [one revealing frame](../skills/cgpilot/references/method.md#first-check) before applying it across shots. Planning and critique work from supplied material alone and change no stage.

| Stage | Skill references |
| --- | --- |
| Brief | Start from references or text, [look references from Scout](../skills/cgpilot/references/team.md#look-references), [interview](../skills/cgpilot/references/interview.md), [cuts](../skills/cgpilot/references/sequence.md). |
| Layout | [Camera and light](../skills/cgpilot/references/cinematography.md), [reference matching](../skills/cgpilot/references/direction.md#match-the-camera), [shot count](../skills/cgpilot/references/sequence.md) |
| Models | [Modeling for the shot](../skills/cgpilot/references/modeling.md), [asset source order](../skills/cgpilot/references/assets.md#source-order), [Scout](../skills/cgpilot/references/team.md#sourcing-assignment), [rights](../skills/cgpilot/references/rights.md) |
| Lookdev | [Render quality](../skills/cgpilot/references/rendering.md), [beauty frames](../skills/cgpilot/references/review.md#shot-previews), [asset stills](../skills/cgpilot/references/review.md#standalone-asset-stills) |
| Rig | [Joint limits](../skills/cgpilot/references/motion/human.md#anatomy-and-joint-limits), [mechanisms](../skills/cgpilot/references/motion/mechanisms.md#mechanisms), [skin weights](../skills/cgpilot/references/motion/human.md#skin-weights), [Motion Reviewer](../skills/cgpilot/references/team.md#motion-review) |
| Animation | [Motion references](../skills/cgpilot/references/motion/fundamentals.md#motion-references), [weight and inertia](../skills/cgpilot/references/motion/fundamentals.md#weight-and-inertia), [contact](../skills/cgpilot/references/motion/fundamentals.md#contact-that-survives-revisions) |
| Finish | [Passes](../skills/cgpilot/references/rendering.md#passes), [EffectCraft](../skills/cgpilot/references/craft.md#effectcraft), [SoundCraft](../skills/cgpilot/references/craft.md#soundcraft), [shared review versions](../skills/cgpilot/references/review.md#one-version-per-shared-review) |

Blender saves and capture follow [its native workflow](../skills/cgpilot/references/blender.md). The optional viewport encoder needs FFmpeg with libx264 and ffprobe.

## Example: a Models gate

After Layout, enter Models, verify references and plan every hero by its stable ID. IDs are case-insensitive. Use letters, digits or underscores, with dots and hyphens allowed after the first character. Reserve `reference`, `completeness`, `frame`, `light` and `materials` for shared checks. Name every other noticeable area with `--zone`, or use `--no-zones` for a plain backdrop. For an intentionally empty inventory use `--no-heroes`. Replan older empty inventories explicitly.

```sh
python3 scripts/stage.py enter "$ROOT" models
python3 scripts/stage.py plan "$ROOT" models --hero part_a part_b --zone floor backdrop --frames 1 48
```

This plan requires 23 files. The Reviewer sees the brief and frames before the inventory. Each decision names its subject before the colon.

```text
KEEP | reference: construction and scale verified
KEEP | completeness: required cues visible at delivery size
KEEP | frame: 8/10, light and depth match the reference
KEEP | floor: 7/10, wear and joints read at delivery size
KEEP | backdrop: 8/10, falloff matches
KEEP | part_a: 8/10, silhouette and support match
FIX | part_b: 5/10, uneven contact at f48
```

After correction, return matching views to the same Reviewer. A same-round recheck restates all decisions for the affected ID. A new round reviews everything except subjects brought along with `plan --carry`: the reference and unchanged heroes that hold only `KEEP`. Missing subjects block both `check` and `pass` even with an auditor PASS. Audit Models here only if Lookdev is skipped. A ready check exits 0, a refusal exits 1.
