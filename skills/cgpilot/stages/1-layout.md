# Stage 1 · Layout

Lock what the camera sees before building anything final.

1. [References first](../references/gates.md#references-first): approved look references, film frames or photos for camera height, lens, horizon and staging, and real sizes of key elements.
2. Choose [shot count](../references/sequence.md), [viewpoint and lens](../references/cinematography.md). For reference matches, [match the camera](../references/direction.md#match-the-camera) first.
3. Block the scene with true-scale proxies. Mark first and second read, quiet space and depth planes.
4. Block rough timing for moving subjects and camera in seconds.
5. Render the first [look frame](../references/gates.md#look-frame): rough final light, sky and base materials on the proxies, in the final renderer. Set light direction, contrast and atmosphere against the reference now, while changes are cheap.
6. Write `elements.md`: every element the frame needs, marked hero, support or zone, with its closest view. Models builds from this list.

## Gate · light depth

Plan evidence with `stage.py plan "$ROOT" layout --frames <key beats> [--motion]`. Capture `reference.md`, solid-shaded stills through the shot camera, `look_frame.png`, `reference_compare.png` with the look frame beside the reference, and a proxy playblast for motion.

Review: Reviewer, the reference first, then a blind pass on composition and completeness with a scored `frame` decision. Show the artist the comparison. Then [the gate](../references/gates.md#run-a-gate). The artist approves the brief and camera: `stage.py pass "$ROOT" layout --artist "<who, quote>"`.
