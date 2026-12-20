---
name: cgpilot
license: MIT
metadata:
  version: "0.4.0"
description: "Plan, build or review CG shots and sequences in Blender and ArtCraft through gated stages: brief, layout, models, lookdev, rig, animation, finish. Use for 3D scenes, PBR sourcing, camera and lighting, skin weights, rendering, compositing, motion graphics, picture-led sound design and asset clearance."
---

# cgPilot

Put the artist's intent first. Spend effort where it changes the shot. Use the user's language, record decisions in English and preserve screen text. Discussion and skill edits leave production untouched. Pause stops helpers too.

## Route

- [Start or resume](references/handoff.md#start-or-resume). Run `scripts/stage.py status "$ROOT"` each production turn. For new work without images, offer references first or text, then create the project, run `init` and `enter brief`. At forks recommend one of 2–3 options.
- Read only the active step via `enter`. Follow [references, review and returns](references/gates.md). Four audits cover Direction, Visual, Motion and Delivery. Recheck changed work and affected dependencies. Keep independent work moving.
- One lead edits via [local MCP](references/method.md#run-local). Confirm the target, [test one frame](references/method.md#first-check) and batch changes. Parallel [helpers](references/team.md) stay read-only. See [model choices](references/models.md).
- Respect chosen hosts. For [Blender](references/blender.md) and [Craft apps](references/craft.md), reconnect on failure and report blocked edits. Prefer [cleared assets](references/rights.md). Ask before purchases, sign-ins or paid generation.
- [Deliver](references/handoff.md#delivery) verified outputs, paths, assumptions and remaining issues.
