# Creative review

Start at delivery size. Name what works, locate the largest visible issue and recommend a correction with a decisive test. Compare one variable at a time in matched conditions. Keep A/B labels stable. Show requested milestones. Wait at explicit approval points.

## Independent model review

Include sourced and custom models affecting focus, scale, action, silhouette, depth or credibility. Group assemblies unless roles differ. Sample identical copies at the hardest placement. Reassess after changes to use, contact, view or asset.

1. Give an [independent Reviewer](team.md#independent-review) the intent, reference, subject list, shot and closest relevant view. Batch models but keep one decision per distinct use.
2. Check construction, proportions, silhouette, connections, contact and integration. Separate geometry, surfaces and motion. Report view, observation, visible quality /10 and decision. Leave unassessable scores blank. 5 indicates distracting defects, 7 credible with weaknesses, 9 convincing at intended distance.
3. **KEEP** permits dependent work for this stage. **FIX** requires correction and independent recheck. **NEEDS EVIDENCE** leaves that judgment pending. Prioritize up to three fixes, keep other findings open and check for regressions. A score cannot overrule a defect or replace artist approval.

## Standalone asset stills

Reuse suitable beauty or capture one authorized final-quality production still. Show actual shaders, maps, modifiers, displacement and color transform. Use neutral or raking light, relevant reflections, support and intended scale. Prefer a full-density crop over a quality reduction.

Inspect mapping, seams, texture scale, relief, wear and highlight continuity. A studio view leaves integration open. Flat previews cannot establish final shading. Honor render limits and label missing evidence.

## One version per shared review

Share one increasing v### across shots, stills, movies and variants. Preserve published versions. Omit letters for single results. Verify pose, orientation, legibility, duration and decoding before publication. Remove only disposable work of this pass.

With a saved master use one [review batch](../scripts/project.py). Request each path once. Supply registered shot IDs. Raise errors inside the context. Read final paths from `batch.files` after exit.

```python
with project.review() as batch:
    copyfile(still, batch.path("SH010", "A", frame=48))
    copyfile(movie, batch.path("SH020", "A"))
```
