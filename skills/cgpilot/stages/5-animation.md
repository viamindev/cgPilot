# Stage 5 · Animation

After Rig, even with Lookdev open. Work in order within this stage. Skip irrelevant passes.

1. [Reference](../references/motion/fundamentals.md#motion-references). Match real speed, support and load. Map events to frames. Wait for Motion Reviewer `KEEP | reference: <action>`.
2. Mechanics. Identify the driver, constraints and next support.
3. Block the main masses at layout beats. Compare silhouettes and timing at playback speed.
4. [Weight and balance](../references/motion/fundamentals.md#weight-and-inertia). Match load transfer and braking before limb polish.
5. [Contacts](../references/motion/fundamentals.md#contact-that-survives-revisions). Check limb paths through transitions.
6. Secondary motion. Isolate delay, reversal and recovery.
7. [Cloth](../references/motion/cloth.md#cloth), simulated effects and details follow the settled action. Cache smoke, fluid and debris under `Cache/<ID>/`, then check scale, speed and collisions against footage. Shade them in Lookdev.
8. Recheck the reloaded result. Hand off only decisions, evidence paths and open issues.

At blocking and final review run `stage.py motion "$ROOT" walk` (or body, hands, animal, machine, cloth, general). Give a fresh Motion Reviewer the first prompt before diagnostics. Save its reply under the printed filename beside reviews. Repeat for focused checks. [Review by action](../references/team.md#motion-review).

## Gate · full depth

Run `stage.py plan "$ROOT" animation` with `--dynamics` for physical motion including armatures or `--self-contact` for deformation including visible skinned meshes (implies dynamics). Capture current manifest, frames, FPS and [motion evidence](../references/motion/validation.md#motion-evidence). Compare matching events in `reference_compare.png`. Include `reference.md`, camera and alternate playback, worst frames and both independent result reports. Reviewer checks staging and readability. Motion Reviewer checks all movement. Then [the gate](../references/gates.md#run-a-gate).
