# Modeling for the shot

## Define what matters

Before sourcing, study real views, dimensions and demonstrations of assembly, use and service. Separate observed construction from concept assumptions.

Read the [composition](direction.md#match-the-camera) by depth and function. Map heroes, support, background and quiet space. Trace connections through supports, joints and endpoints. Define what must read at the closest view. Preserve functional regularity. Vary wear and repairs where the story warrants it.

## Build and verify

1. **Source.** [Find models and PBR](assets.md#source-order), including donor parts. [Inspect native files](assets.md#import-and-validate) before adapting. Compare evaluated viewport and render geometry. Build remaining gaps and resolve placeholders.
2. **Form.** Use monochrome Solid with readable shadows. Return to the full frame between detail passes. Compare matched crops and silhouettes. Check thin features in outline before changing thickness. Honor artist stops before shading.
3. **Fit.** Sample evaluated contact across the footprint or perimeter from multiple sides. For suspected intersections use [preflight.overlaps](../scripts/preflight.py) on evaluated triangle pairs in one coordinate space. Touching also counts. Use sections for hidden gaps, overlaps and internal duplicates. Judge intentional joints and tolerances by function and scale. Check tool access, bend radii, entries and intermediate supports. Verify pivots and clearance throughout travel, using a swept envelope for static work.
4. **Repeat.** Test [one installation](method.md#first-check), then recheck affected instances and neighbors. Return matching views to the [same reviewer](review.md#independent-model-review). Stop when required checks pass, fit is sound and more detail leaves the shot unchanged.
