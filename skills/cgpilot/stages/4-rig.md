# Stage 4 · Rig

Controls and skin weights for everything that deforms, on locked topology.

1. Build or adapt the rig. Set [joint limits](../references/production.md#anatomy-and-joint-limits) per local axis.
2. Paint and check [skin weights](../references/production.md#skin-weights), including clothing and corrective shapes.
3. Run a range-of-motion test: each joint to its limits, combined bend and twist, and the hardest poses the layout needs.

## Gate · full depth

Plan evidence with `stage.py plan "$ROOT" rig --hero <rigged names>`: ROM playblast, extremes from two angles and weight maps for critical joints.

Review: Anatomy Reviewer for people, animals and limbs. Reviewer for mechanical rigs. Then [the gate](../references/gates.md#run-a-gate).
