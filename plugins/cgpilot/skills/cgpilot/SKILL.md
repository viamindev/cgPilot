---
name: cgpilot
license: MIT
metadata:
  version: "0.3.4"
description: "Plan, build or review CG shots and sequences in Blender and ArtCraft through gated stages: brief, layout, models, lookdev, rig, animation, finish. Use for 3D scenes, PBR sourcing, camera and lighting, skin weights, rendering, compositing, motion graphics, picture-led sound design and asset clearance."
---

# cgPilot

Use the user’s language. Record decisions and lessons in English. Preserve names, credits and screen text. [Model choices](references/models.md) per client.

## Scope

Discussion, critique, choices and skill edits leave production untouched. Pause stops all work, including helpers.

Start or resume from [decisions](references/handoff.md#start-or-resume). Respect approvals. Decide routine matters. At key decisions offer 2–3 options and recommend one.

## Stages

Production runs as gated stages, tracked by `scripts/stage.py` in the project root. Run `stage.py status` at the start of every production turn and after any resume.

A new piece starts at Brief, before any project folder exists. Unless images are attached, first ask whether to start from references or from text and recommend references. Then create the project, run `stage.py init` and `stage.py enter brief` for the remaining steps.

| # | Stage | Passes when |
| --- | --- | --- |
| 0 | Brief | The artist approves the brief |
| 1 | Layout | Reference, camera, proxies and beats KEEP, artist approves the camera |
| 2 | Models | Reference, completeness and every hero model KEEP, topology locked |
| 3 | Lookdev | Reference, light and materials KEEP in the final renderer |
| 4 | Rig | Reference, deformation and articulation KEEP through range of motion |
| 5 | Animation | Reference and motion KEEP at delivery speed |
| 6 | Finish | Reference KEEP, outputs verified, render quality KEEP |
| 7 | Final review | No open FIX, artist approval |

Lookdev and Rig run side by side after Models. The brief decides which stages apply.

Work only inside the active stage. `stage.py enter` prints its steps; read them there, one stage at a time. Every build stage starts from [real references](references/gates.md#references-first) and builds only after the reviewer keeps them. Every stage closes through [the gate](references/gates.md): fixed evidence, independent reviewers, a Gatekeeper audit and `stage.py pass`. A failed check returns to the [stage that owns its cause](references/gates.md#returns).

## Production rules

Preserve chosen hosts and files. Free, open-source defaults — [Blender](references/blender.md), [EffectCraft](references/craft.md#effectcraft), [SoundCraft](references/craft.md#soundcraft) and FilmCraft.

One lead edits via MCP from a [session on the machine that runs the apps](references/method.md#run-local). [Reuse sessions and batch commands](references/method.md#mcp-sessions-and-batches). Verify project and target before writing. Reconnect [Craft](references/craft.md#mcp-connection) or Blender on failure. Report blocked edits.

Helpers stay read-only within their [roles](references/team.md). Download free, commercially cleared assets yourself and [check rights](references/rights.md) per asset. Ask before purchases, sign-ins and paid generation. [Try one representative frame](references/method.md#first-check) before wider changes. [Deliver](references/handoff.md#delivery) verified outputs, paths, assumptions and unresolved issues.
