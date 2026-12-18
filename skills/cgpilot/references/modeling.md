# Modeling for the shot

## Define what matters

Start with the brief, intended style and closest required view. Study how the subject looks, behaves and relates to its surroundings. Where physical function matters, identify support, load transfer and required clearances. For realism, check unfamiliar details against real examples at both scene and detail scale. Separate observations from assumptions, especially with generated concepts.

Read the [composition](direction.md#match-the-camera) from foreground to background and edge to edge. Identify what draws attention, what establishes scale, depth, action or atmosphere, and where the frame needs quiet space. Note placement, repetition, overlap and visibility where they affect the result. Preserve intentional departures from the reference.

## Build and verify

1. [Source models and PBR](assets.md#source-order) first. Reuse suitable assets or parts, [inspect the source](assets.md#import-and-validate) and model only remaining gaps. Account for unfinished placeholders before approval.
2. **Form.** Use a single neutral color in Solid or an equivalent view with readable shadows. Check composition, silhouette and negative space in the full frame. Inspect uncertain areas from another angle and up close. Honor requested approval points before shading.
3. **Fit.** Check actual support and alignment on the evaluated surfaces. Look for unintended gaps, intersections and duplicate or disconnected geometry. Inspect hidden sides where needed. Measure ambiguous clearances relative to scale. For motion, check the entire path between key poses.
4. **Repeat and finish.** Verify [one representative use](method.md#first-check) before propagating changes. Recheck affected neighbors and instances. Return the same view and detail crop for [independent review](review.md#independent-model-review), then confirm the whole frame. Stop refining once required checks pass, no fit defects remain and further detail would not affect the intended views or motion.
