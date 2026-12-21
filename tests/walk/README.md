# Walk repair benchmark

Use an empty directory outside the checkout with Python, NumPy, SciPy and Pillow 10.1+. Save [walk.bvh](https://raw.githubusercontent.com/wspr/bvh-matlab/master/walk.bvh) there. The script checks its SHA-256. Keep motion data and images outside Git.

1. Run `python /path/to/bench.py`. It samples 80 frames at 30 fps from the 120 Hz recording, distorts four controls and holds foot tracks fixed. Reserve the source code, controls and scores for the evaluator.
2. Give two independent leads identical sheets and the task below. Change only the instruction packet. For each revision concatenate Stage 5, the Motion Reviewer profile and the output of `guide.py production#walking production#weight-and-inertia production#contact-that-survives-revisions production#motion-evidence team#motion-review`. Record the model and exact packets.
3. Save numeric replies as Before.json and After.json. Run `python /path/to/bench.py Before.json After.json`. This replaces the sheets. For blind judging, copy the controls to X.json and Y.json in secret random order and rerun with those names. Show only REF, X and Y. Ask which looks more natural, what gives it away first and which fix matters most. Allow ties.
4. Report RMS position errors in capture units over all frames, worst right knee distance and blind preference separately. Check zero foot error. Fixed feet do not establish loading. One constrained trial cannot establish general quality or continuous timing.

## Task

Match INPUT to REF in one visual pass. Right side amber, hips red, side and rear. Identify decisive frames. Return one JSON object. Use the smallest supported corrections. Leave uncertain controls unchanged. Hip height lift adds native units (9.7 pixels per unit), range −0.5 to 1.05, default 0. Lateral sway and arm swing are multipliers from 0 to 4, default 1. Pole corrects right knee deviation around f42 in degrees from −40 to 40, default 0. Negative moves left in rear view. Keys are `lift`, `sway`, `swing`, `pole`. Foot tracks are locked. State limits. Under 180 words.

## Braking trial

Use [CMU 16_33 slow walk and stop](https://raw.githubusercontent.com/adventuring/mocap/master/CMU/16.run,jump,walk/16_33.slow-walk,stop.bvh) as `stop.bvh`. Data from Carnegie Mellon’s Motion Capture Database, supported by NSF EIA-0196217. BVH conversion by Bruce Hahne. Keep both captures local.

Run `python /path/to/bench.py --stop` to sample 72 frames at 30 fps. Compare the last plant, arm reversal and recovery in the same independent trials. Request a separate JSON containing only integer `advance` from −8 to 8. Positive values advance the entire pose near f43 with diminishing effect toward the ends. Default 0. Use `--stop X.json Y.json` for scoring. Here foot timing can change. Report timing and pose error separately. Coordinate scales differ across captures.

For each matched version compare the protected tracks too. Repeat trials before inferring an improvement. Save instructions and numeric controls outside the repository. Treat identical results as ties.

## Optional measured pass

Run `python /path/to/probe.py trial.json > refined.json` on each complete control set under identical conditions. Score with the same benchmark. The probe tries four nearby values per control once, holding other controls fixed. Reject any increase in hip, knee, foot or shoulder-relative hand RMS. Inspect peak errors and playback separately. This diagnostic uses full 3D ground truth unavailable to the visual leads. Keep its results separate from blind rankings.

## Optional real video

In a separate environment install MediaPipe and OpenCV (tested with Python 3.12, mediapipe 1.5.0 and opencv-contrib-python 5.1.0.95). Use a permitted upright single-person clip and a local [Pose Landmarker model](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker). Run `python scripts/pose_reference.py walk.mp4 model.task tracks.json` from the installed skill, passing absolute project cache paths. Optional `--crop X Y W H` removes borders. Confirm frame count and timestamps independently. Record clip and model hashes.

Compare Lite, Full and Heavy with identical inputs. Mark near-side joints on unseen frames before revealing tracks. Check silhouettes and side identity at crossings, signed offsets at reversals, coverage per limb and processing time. Compare raw and filtered peaks. Reject a smoother result that loses the intended beat. A second view is needed for hidden motion. Use projected tracks only as reference evidence.

Compare [RTMPose](../../docs/motion-research.md#one-camera) on the same crop and times. Check a crossing, a genuine hold and repeated frames during motion. Verify exclusions, review flags and adjacent frames around each heel or toe cue. Keep frame indices and times intact. For calibrated views, triangulate from all but one camera and compare projections in the omitted view. Rotate the holdout. Report coverage alongside pixel errors on common observations. Check static landmarks before attributing offsets to motion.

For retargeting, test clean motion and an injected drift. Compare the original with a rigid lock and a correction limited to the active patch. Check the forefoot, pitch, knee and pelvis through release. Repeat on a stop and a turn. Separate drift from heading. Report marking cost and timing error. For [paired captures](../../docs/motion-research.md#depth-and-transfer), reserve entire performers. Compare joint curves, toe clearance and peak timing before and after constraints at the original timestamps.
