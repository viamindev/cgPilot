# Stage 1 · Layout

Lock what the camera sees before building anything final.

1. Choose [shot count](../references/sequence.md), [viewpoint and lens](../references/cinematography.md). For reference matches, [match the camera](../references/direction.md#match-the-camera) first.
2. Block the scene with true-scale proxies. Mark first and second read, quiet space and depth planes.
3. Block rough timing for moving subjects and camera in seconds.
4. Write `elements.md`: every element the frame needs, marked hero, support or background, with its closest view. Models builds from this list.

## Gate · light depth

Plan evidence with `stage.py plan "$ROOT" layout --frames <key beats> [--motion]`. Capture solid-shaded stills through the shot camera and a proxy playblast for motion.

Review: Reviewer, blind pass on composition and completeness. Then [the gate](../references/gates.md#run-a-gate). The artist approves the camera: `stage.py pass "$ROOT" layout --artist "<who, quote>"`.
