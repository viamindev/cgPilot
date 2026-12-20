# Stage 4 · Rig

Controls, pivots and skin weights for everything that deforms or articulates, on locked topology.

1. [References first](../references/gates.md#references-first): sources for every limit, range and travel, from anatomy sources, the real part's drawings or specifications, or footage. Label estimates.
2. Build or adapt the rig. Set [joint limits](../references/production.md#anatomy-and-joint-limits) per local axis for bodies and [pivots, linkages and end stops](../references/production.md#mechanisms) for mechanisms.
3. Paint and check [skin weights](../references/production.md#skin-weights), including clothing and corrective shapes.
4. Run a range-of-motion test: each joint to its limits, combined bend and twist, and the hardest poses the layout needs.

## Gate · full depth

Plan evidence with `stage.py plan "$ROOT" rig --hero <rigged names>`: `reference.md`, ROM playblast, extremes from two angles and weight maps for critical joints.

Review: Motion Reviewer checks the reference, then reports each rig under its planned ID before the colon. Then [the gate](../references/gates.md#run-a-gate).
