# Stages and subagents

[README](../README.md) · [Install](install.md) · [How gates work](#every-gate-runs-the-same-loop) · [What each stage draws on](#what-each-stage-draws-on) · [Example](#example-a-models-gate)

The lead runs production as eight gated stages and edits alone. Helpers never touch the scene. Each stage closes only when independent helpers have judged the evidence and [stage.py](../skills/cgpilot/scripts/stage.py) accepts the gate.

```text
Brief → Layout → Models ─┬→ Lookdev ──────────────┐
                         └→ Rig → Animation → Finish → Final review
```

| Stage | Lead builds | Reviewed by |
| --- | --- | --- |
| Brief | Interview, references, which stages apply | Artist |
| Layout | References, then camera, proxies, beats, element list | Reviewer: the reference, then the frame. Then artist |
| Models | References per hero, then sourced and modeled geometry, rough light, locked topology | Reviewer: the reference, completeness blind, then each hero against its reference |
| Lookdev | Material and light references, then materials and final light | Reviewer: the reference, then light and materials separately |
| Rig | Sourced ranges and travel, then controls, joint limits, pivots, skin weights, range of motion | Motion Reviewer: the reference, then bodies and mechanisms |
| Animation | Motion reference, then blocking to final motion | Motion Reviewer: the reference, then motion. Reviewer: framing |
| Finish | Grade target and sound references, then render, comp, edit, sound | Reviewer: the reference, then matched frames |
| Final review | The whole piece at delivery speed against the brief references | Reviewer, Motion Reviewer, artist |

## Every gate runs the same loop

1. [References come first](../skills/cgpilot/references/gates.md#references-first). The lead gathers real references for the stage and builds only after the reviewer keeps them. Every gate needs that `KEEP | reference` line.
2. `stage.py plan` fixes the evidence list. Heroes get the same six angles and a wireframe whether they flatter the work or not, so the lead cannot pick only good views.
3. Reviewers see the brief and evidence first and the build list only afterwards. They end with `KEEP`, `FIX` or `NEEDS EVIDENCE` lines that the script reads.
4. The lead fixes up to three findings per round and recaptures. A file copied unchanged from the last round does not count as a recheck. After three rounds the artist decides: continue, accept waivers or reopen an earlier stage.
5. The Gatekeeper audits the process: every planned file present, the right roles, a decision per hero, earlier findings rechecked, no work from a later stage. It returns `VERDICT | PASS` or `BLOCK`.
6. `stage.py pass` refuses until evidence, decisions and the PASS verdict are all on disk. Brief, Layout and Final review also need the artist.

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
| Rig | [Joint limits](../skills/cgpilot/references/production.md#anatomy-and-joint-limits), [mechanisms](../skills/cgpilot/references/production.md#mechanisms), [skin weights](../skills/cgpilot/references/production.md#skin-weights), [Motion Reviewer](../skills/cgpilot/references/team.md#motion-review) |
| Animation | [Motion references](../skills/cgpilot/references/production.md#motion-references), [weight and inertia](../skills/cgpilot/references/production.md#weight-and-inertia), [contact](../skills/cgpilot/references/production.md#contact-that-survives-revisions) |
| Finish | [Passes](../skills/cgpilot/references/rendering.md#passes), [EffectCraft](../skills/cgpilot/references/craft.md#effectcraft), [SoundCraft](../skills/cgpilot/references/craft.md#soundcraft), [shared review versions](../skills/cgpilot/references/review.md#one-version-per-shared-review) |

Blender saves and capture follow [its native workflow](../skills/cgpilot/references/blender.md). The optional viewport encoder needs FFmpeg with libx264 and ffprobe.

## Example: a Models gate

A sedan turns into the Alder Creek Motel lot. Layout has passed. The lead enters Models, gathers photos, drawings and dimensions of a 1967 sedan and the motel, has the Reviewer keep them, builds and plans the evidence:

```sh
python3 scripts/stage.py enter "$ROOT" models
python3 scripts/stage.py plan "$ROOT" models --hero sedan motel --frames 1 48
```

```text
Stages/models/
  r1/
    evidence/   plan.json, reference.md, camera_f0001.png, camera_f0048.png, manifest.json, elements.md,
                sedan_front.png … sedan_three_quarter.png, sedan_wire.png, motel_*.png, reference_compare.png
    reviews/    reviewer.md
  r2/
    evidence/   the same list, recaptured
    reviews/    reviewer.md
    gatekeeper.md
```

The Reviewer sees the brief and the frames first, then the build list. Round 1 ends with:

```text
KEEP | reference: 1967 sedan photos from four sides and motel facade
KEEP | scene: every element from elements.md reads at delivery size
KEEP | motel: silhouette, scale and roof overhang
FIX | sedan: rear wheel floats 4 cm above the asphalt at f48
```

`stage.py pass` refuses while the FIX is open. The lead lowers the wheel, runs `stage.py next-round`, recaptures and returns the same views to the same Reviewer. Round 2 ends with `KEEP | sedan: wheel contact at f1 and f48`.

The Gatekeeper then reads the plan, the evidence, both rounds and `state.json`. It confirms that all 20 planned files exist, that both heroes have decisions, that the round 1 FIX was rechecked by the same role and that no final materials appear yet. It ends with `VERDICT | PASS`, and `stage.py pass "$ROOT" models` opens Lookdev and Rig.
