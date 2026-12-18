# Stage 2 · Models

Fill the layout with real geometry. Light only enough to read form.

1. Follow [modeling for the shot](../references/modeling.md). Source models and PBR before modeling gaps. Clear [rights](../references/rights.md) per asset.
2. Spend detail by importance from `elements.md` and the closest view.
3. Use a neutral rough light rig that reveals silhouette and contact. Final light belongs to Lookdev.
4. For anything that deforms, finish clean deforming topology. Topology locks at this gate.

## Gate · full depth

Plan evidence with `stage.py plan "$ROOT" models --hero <hero names> --frames <key beats>`. Hero stills come from all six fixed angles plus wireframe, so the reviewer sees the back and underside too. Write `manifest.json` with [manifest.py](../scripts/manifest.py).

Review: Reviewer in two passes: scene completeness blind, then model quality per use. Then [the gate](../references/gates.md#run-a-gate).
