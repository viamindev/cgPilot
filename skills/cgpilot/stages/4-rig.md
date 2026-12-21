# Stage 4 · Rig

Controls, pivots and skin weights for everything that deforms or articulates, on locked topology.

1. [References first](../references/gates.md#references-first): sources for every limit, range and travel, from anatomy sources, the real part's drawings or specifications, or footage. Label estimates.
2. [Test rig fit](../references/motion/human.md#anatomy-and-joint-limits) on existing characters. Adapt or build the rig. Set joint limits per local axis for bodies and [pivots, linkages and end stops](../references/motion/mechanisms.md#mechanisms) for mechanisms.
3. Paint and check [skin weights](../references/motion/human.md#skin-weights), including clothing and corrective shapes.
4. Test combined extremes and demanding poses. In a reversible rig test, drive each limiter past both stops and read actual local travel independently at root and child. Combine load, bend and twist. Isolate the body and clothing and check [self-contact](../references/motion/validation.md#motion-evidence) within and across meshes. Restore the saved motion and recheck contacts and in-betweens.

## Review

Plan evidence with `stage.py plan "$ROOT" rig --hero <rigged names>`: `reference.md`, ROM playblast, extremes from two angles and weight maps for critical joints.

Review: Motion Reviewer checks the reference, then reports each rig under its planned ID before the colon. Then [check and advance](../references/gates.md#run-a-gate).
