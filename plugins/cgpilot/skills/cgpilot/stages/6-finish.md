# Stage 6 · Finish

Render, comp, edit and sound. Starts after Lookdev and Animation pass or are skipped.

1. [References first](../references/gates.md#references-first): a grade target from the approved look references, atmosphere and glow references, and recordings of the real sound sources.
2. Set the shared [quality target](../references/rendering.md) and plan passes. Test the [comp handoff](../references/layout.md#render-and-compositing-handoff) on one frame.
3. Render a beauty test in the final light. When anything moves, cover the start, fastest, closest and last frames, plus a short run of consecutive frames. Check shadows, exposure, noise and denoiser flicker before queueing the range. [Return](../references/gates.md#returns) light problems to Lookdev.
4. **Wait for the artist.** Show the beauty test frames and, when anything moves, the approved playblast. State the expected render time. Queue the full render only after a clear yes, recorded with `stage.py approve "$ROOT" finish --artist "<who, quote>"`. A later change to an earlier stage needs a new yes.
5. Render, then comp and grade against the grade target in [EffectCraft](../references/craft.md#effectcraft) or the chosen host.
6. Cut and mix with [SoundCraft](../references/craft.md#soundcraft) when sound is in scope.

## Review

Plan evidence with `stage.py plan "$ROOT" finish`: `reference.md`, `delivery_check.md`, `manifest.json` from the rendered scene, the final graded `look_frame.png` and matched frames. When anything moves, `matched_frames.png` includes consecutive crops. `delivery_check.md` holds the FILE PRESENT, METADATA VERIFIED and DECODE VERIFIED results from [shared review](../references/review.md#one-version-per-shared-review).

Review: Reviewer, the reference first, then matched frames for noise, edges, color against the grade target and sync, with a scored `frame` decision on the graded frame. Then [check and advance](../references/gates.md#run-a-gate).
