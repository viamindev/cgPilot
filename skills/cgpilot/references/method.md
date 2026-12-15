# Production lessons

**Test the most expensive assumption with the least expensive useful check.** Start searching for real surfaces and models early in authorized production. Skip a test when its outcome cannot affect a decision or a required verification.

| Situation | Effective approach | Stop or change direction when |
|---|---|---|
| One reference and a moving camera | Match perspective and scale with volumes. Inspect the side and rear early. | If the frame breaks apart off axis, fix depth before materials. Lock approved landmarks once they match. |
| A complex object or distinctive surface | Search for geometry and PBR independently. Check supplied files, local assets, exact matches, equivalents and donor parts. | Accept an accurate silhouette with repairable shading. Replace poor curves before rigging. Custom work is a fallback when allowed. |
| A promising listing | Verify access, license, map coverage, a readable package and movable parts. Test one candidate in a temporary collection. | Avoid downloading an entire category. On failure, retain verified parts, change source or use a fallback. |
| A flat night shot | Check scale, highlights, edges and glazing in neutral light first. Then test one relevant area with the intended light if permitted. | Do not hide weak surfaces with fog or judge final PBR by flat preview colors. |
| Detail without realism | Prioritize the main contact surface. On wet pavement, consider water edges, relief, broken reflections and tire support. | If the effect appears only in a diagnostic view, revisit placement, scale or light before adding another effect. |
| Animation changes | Establish the path, support and stop, then rotation, load transfer and secondary response. Check contact numerically and visually. | Road changes require new contact keys. A light color adjustment does not require rebuilding the rig. |
| Dense vegetation or repeated props | Share geometry, vary detail by distance and protect nearby silhouettes. Anchor roots and stagger wind response. | Address noticeable repeats with grouping, silhouette and timing before adding subdivisions. |
| Revisions | Batch changes by cause and inspect the same frames. Capture a short window for local events. | Recapture the whole shot when a global camera, lighting or timing change invalidates earlier frames, or for delivery. |
| Multiple looks | Keep one verified master. Vary lighting, weather or visibility and compare the same pose and keys. | Keep variants in the same scene unless independent project files are requested. |
| Time pressure | One lead edits the scene while a second artist researches or reviews an independent question. | Skip parallel work when it would duplicate effort. Stop when the result meets the brief. |

## Lessons from a rainy exterior

These measurements show why a decision mattered in one production. They are examples, not performance guarantees.

- Four timeouts of about 35 seconds each spent roughly 140 seconds on one roof map. Check the cache and file digest, cap connection time and have a substitute ready.
- Two full 396-position captures took about 110 and 118 seconds. A targeted capture of 106 time positions took about 30 seconds. Cameras and conditions varied, so the times do not establish a universal speedup.
- 1,538 raw 1280 × 720 RGBA frames occupied 5,669,683,200 bytes. One 396-frame pass alone takes about 1.46 GB. Stream sequential footage into the encoder and retain only necessary source segments for revisions.
- Numerical checks across 396 frames covered reverse seeking, anchored roots, contact and effect toggles. Geometry and rig fingerprints agreed across three light variations. Those checks establish consistency. Inspect actual images to judge artistic quality.
- A forest used 406 trees sharing 12 source meshes. The shot benefited more from distinct nearby silhouettes than from unique geometry on every tree.

## The shortest useful iteration

1. Name the visible risk and the frame or view where it matters.
2. Choose the evidence. A file list can answer a missing-map question. Contact needs geometry, timing needs motion, and a material highlight needs a permitted shaded view.
3. Change one related set of causes. Compare the same frame. If nothing meaningful changed, revisit the cause.
4. Preserve approved choices and address the next visible issue. On pause, leave the current state intact.
