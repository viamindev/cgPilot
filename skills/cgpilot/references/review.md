# Creative review

At delivery size, does the shot feel convincing for its intent? What breaks the illusion first? Pick one high-impact fix. Preserve successful choices. Compare matched A/B views changing one variable. Keep gains, revert regressions and retest combined changes in context. Keep labels stable. Show requested milestones. Wait at approval points.

[Read the scene](direction.md#read-the-scene). Separate fixes from optional ideas. Rank up to three suggestions by visible benefit against cost. Give each a quick test. Skip low-value changes.

## Shot previews

Build lighting, materials and effects for the [final renderer](rendering.md). Check composition, timing and dynamics in short viewport playback. Use a matched still for small visual edits.

For each new shot or major change to lighting, materials, effects or framing, also render one representative beauty frame in the final renderer. Use the shot camera, production lighting, render visibility, shaders, textures and color transform. Choose the most revealing moment. Compare with the matching viewport frame for missing elements, lost separation, unreadable details and shading defects. Fix the cause and render that frame again to verify.

For reference matches, have the Reviewer compare composition, lighting and materials against the target in a matched final-quality still before production animation. Use delivery size and matching crops. If the artist chooses a different order, keep unverified aspects open. Recheck the whole shot after corrections.

Reuse a current beauty for timing-only edits. Respect viewport-only requests. Mark unverified appearance **NEEDS EVIDENCE**. Report both checks separately in [one review](#one-version-per-shared-review). Leave production image sequences and pass exports out of previews.

## Independent model review

For standalone models, review the available views and leave scene integration open. For shots, follow this order.

1. **Scene completeness.** Give the [independent Reviewer](team.md#independent-review) the intent, full frame and any approved reference before sharing the build list. Ask what is missing, misplaced, distracting or hard to read across the frame and depth planes. Respect deliberate simplicity. For dense scenes or repeated misses, follow with matched crops.
2. **Reconcile the findings.** Compare the findings with the [intended composition](modeling.md#define-what-matters). Distinguish an absent element from one lost to framing, overlap or lighting. If a required cue cannot be seen in the shot, fix its visibility even when the model exists.
3. **Whole frame and zones.** Score `frame` on the look frame beside its reference, then each [zone](gates.md#zones) on its crop. Smooth, empty or repeated areas a viewer would notice score below 7.
4. **Model quality.** Now share the list and closest relevant views. Cover each important sourced or custom model. Group identical uses at their most demanding placement. Judge [visible form and physical fit](modeling.md#build-and-verify) separately. A convincing silhouette leaves hidden contacts unverified. Request a reverse view or measurement when fit matters. Assess surfaces in [final-quality stills](#standalone-asset-stills) and motion over time. Route significant poses, rigs and movement of bodies or mechanisms to the [Motion Reviewer](team.md#motion-review).

Keep completeness separate from per-use quality. Preserve scores and observations in the original decision lines. Leave unsupported scores blank.

- **KEEP** clears only the assessed aspect and stage. Geometry alone cannot clear lighting, materials or motion.
- **FIX** requires correction and independent recheck. Prioritize up to three fixes and keep other issues open.
- **NEEDS EVIDENCE** leaves an unresolved judgment pending. Get a decisive view or measurement before seeking a second opinion.

Scores below the [floor](gates.md#quality-floor) keep the gate open. A score cannot override a defect or replace artist approval. Return the same view and relevant crop to the same reviewer role. Verify the fix in context and check for regressions. Trace shared changes across affected shots and cuts. Reassess changed cameras or newly prominent uses. Retain prior decisions only where the evidence still applies.

## Standalone asset stills

Reuse suitable beauty or capture one authorized final-quality production still. Show actual shaders, maps, modifiers, displacement and color transform. Use neutral or raking light, relevant reflections, support and intended scale. Prefer a full-density crop over a quality reduction.

Inspect mapping, seams, texture scale, relief, wear and highlight continuity. A studio view leaves integration open. Flat previews cannot establish final shading. Honor render limits and label missing evidence.

## One version per shared review

Increment v### per batch across shots, stills, movies and variants. Preserve published versions. Label alternatives A/B/C.

[`project.review()`](../scripts/project.py) defaults to `shots` (exact registered IDs) for masters in `Scenes/<ID>/` and `shared` (labels) elsewhere. Specify scope in mixed projects. Let errors abort publication. Read `batch.files` after exit.

```python
with project.review(scope="shots") as batch:
    copyfile(checked_still, batch.path("SH010", "A", frame=48))
    copyfile(checked_movie, batch.path("SH020", "A"))
```

Match scene version, contents, camera, frame and size to the report. Check pose, orientation, legibility, duration and decoding before publication. Report separately.

- **FILE PRESENT** — batch confirmed expected nonempty files.
- **METADATA VERIFIED** — dimensions, FPS, frame count, tracks and color tags match.
- **DECODE VERIFIED** — every expected frame decoded cleanly.
- **PLAYBACK REVIEWED** — specify interval watched or heard.
