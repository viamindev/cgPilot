# Creative review

Start at delivery size. Name what works, locate the largest visible issue and recommend a correction with a decisive test. Compare one variable at a time in matched conditions. Keep A/B labels stable. Show requested milestones. Wait at explicit approval points.

## Shot previews

Build lighting, materials and effects for the [final renderer](rendering.md). Check composition, timing and dynamics in short viewport playback. Use a matched still for small visual edits.

For each new shot or major change to lighting, materials, effects or framing, also render one representative beauty frame in the final renderer. Use the shot camera, production lighting, render visibility, shaders, textures and color transform. Choose the most revealing moment. Compare with the matching viewport frame for missing elements, lost separation, unreadable details and shading defects. Fix the cause and render that frame again to verify.

Reuse a current beauty for timing-only edits. Respect viewport-only requests. Mark unverified appearance **NEEDS EVIDENCE**. Report both checks separately in [one review](#one-version-per-shared-review). Leave production image sequences and pass exports out of previews.

## Independent model review

For a first review, cover every sourced or custom model affecting focus, scale, action, silhouette, depth or credibility. Group assemblies unless roles differ. Sample identical copies at the hardest placement.

On revision, carry forward prior decisions only for unchanged uses with matching evidence. Trace shared meshes, materials, rigs and nested compositions to the views they affect. Send the reviewer the changed uses, earlier findings and likely regressions such as contact, occlusion or continuity at a cut. Recheck a newly prominent instance or a changed camera even if the asset is unchanged. Keep open issues pending. Expand the review if the change reaches further or the artist requests a full pass.

1. Give an [independent Reviewer](team.md#independent-review) the intent, reference, subject list, shot and closest relevant view. Batch models but keep one decision per distinct use.
2. Check construction, proportions, silhouette, connections, contact and integration. Send significant human or animal poses and movement to [Anatomy Reviewer](team.md#anatomy-review). Separate geometry, surfaces and motion. Report view, observation, visible quality /10 and decision. Leave unassessable scores blank. 5 indicates distracting defects, 7 credible with weaknesses, 9 convincing at intended distance.
3. **KEEP** permits dependent work for this stage. **FIX** requires correction and independent recheck. **NEEDS EVIDENCE** leaves that judgment pending. Prioritize up to three fixes, keep other findings open and check for regressions. A score cannot overrule a defect or replace artist approval.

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

Check pose, orientation, legibility, duration and decoding before publication. Report separately.

- **FILE PRESENT** — batch confirmed expected nonempty files.
- **METADATA VERIFIED** — dimensions, FPS, frame count and tracks match.
- **DECODE VERIFIED** — every expected frame decoded cleanly.
- **PLAYBACK REVIEWED** — specify interval watched or heard.
