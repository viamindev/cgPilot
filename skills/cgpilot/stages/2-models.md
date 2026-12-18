# Stage 2 · Models

Fill the layout with real geometry. Light only enough to read form.

1. [References first](../references/gates.md#references-first): for each hero, photos from several sides, drawings and real dimensions. Compare every listing and model against them.
2. [Source](../references/assets.md#source-order) models and PBR, clear [rights](../references/rights.md) per asset and download the free choices yourself. Model only the gaps, following [modeling for the shot](../references/modeling.md).
3. Spend detail by importance from `elements.md` and the closest view.
4. Use a neutral rough light rig that reveals silhouette and contact. Final light belongs to Lookdev.
5. For anything that deforms, finish clean deforming topology. Topology locks at this gate.

## Gate · full depth

Plan evidence with `stage.py plan "$ROOT" models --hero <hero names> --frames <key beats>`. Hero stills come from all six fixed angles plus wireframe, so the reviewer sees the back and underside too. `reference_compare.png` puts each hero beside its reference from the matching side. Write `manifest.json` with [manifest.py](../scripts/manifest.py).

Review: Reviewer, the reference first, then two passes: scene completeness blind, then model quality per use against the reference. Then [the gate](../references/gates.md#run-a-gate).
