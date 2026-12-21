# From walking reference to a Blender rig

Start with one stride and a stop. For timing alone, mark contacts on a real-time clip. The optional helper runs MediaPipe or RTMPose locally. Other tools below are alternatives, each with its own setup and terms.

## One camera

Use [MediaPipe](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker) by default. Compare [RTMPose](https://github.com/Tau-J/rtmlib/blob/main/rtmlib/tools/solution/body_with_feet.py) at a crossing or occlusion. [Sports2D](https://github.com/davidpagnon/Sports2D) also measures projected angles. Skip angle comparisons when the subject turns out of plane.

From the skill folder, in a separate Python environment with RTMLib, ONNX Runtime (CPU) and OpenCV, supply one upright clip and a trusted local [HALPE-26](https://github.com/open-mmlab/mmpose/blob/main/configs/_base_/datasets/halpe26.py) SimCC model. Use absolute project cache paths.

```sh
python scripts/pose_reference.py walk.mp4 pose.onnx tracks.json --backend rtmpose
```

Crop one person with `--crop X Y W H`. Use `--exclude left_wrist` only if hidden throughout the clip. Confidence scales differ. For steady profiles, supply screen direction and a measured same-foot period, e.g. `--facing right --stride-ms 1000`. Inspired by [gait-event methods](https://pubmed.ncbi.nlm.nih.gov/17723303/), the helper flags heel-forward and toe-back peaks relative to the same-side hip. Inspect neighboring frames for actual contact, unusual spacing and possible repeats. Indices start at zero. Keep the original timing and gaps. Compare complete intervals before replacing estimates. Isolated replacements can create jumps.

## Depth and transfer

**One camera, uncertain depth.** [WHAM](https://wham.is.tue.mpg.de/) estimates a global trajectory using camera motion and predicted foot contact probabilities. Use it to propose root travel for blocking. Verify each plant against the footage. The [MIT code](https://github.com/yohanshin/WHAM/blob/main/LICENSE) fetches [separate checkpoints and body models](https://github.com/yohanshin/WHAM/blob/main/fetch_demo_data.sh). Check each before use. The [standard SMPL model terms](https://smpl.is.tue.mpg.de/modellicense.html) exclude commercial production.

**Another single-view option.** [GVHMR](https://zju3dv.github.io/gvhmr/) estimates poses relative to gravity and the camera. Skip it for commercial entertainment animation. Its [project license](https://github.com/zju3dv/GVHMR/blob/main/LICENSE) excludes that use for covered code and weights, requires prior registration for eligible organizational or commercial projects and leaves third-party models separate.

**Simultaneous views of one performance.** [Pose2Sim](https://github.com/perfanalytics/pose2sim) triangulates synchronized, calibrated views and offers OpenSim inverse kinematics. Check fixed landmarks and hold out one camera at a time before judging motion. Never combine separate takes for triangulation. Use [gait events](https://github.com/perfanalytics/pose2sim/blob/main/Pose2Sim/Utilities/trc_gaitevents.py) to suggest contact and release frames from marker motion. Check marker names, axes and units first.

**A capture scene in Blender.** For [calibrated recordings from two or more synchronized cameras](https://github.com/freemocap/freemocap/blob/main/freemocap-docs/docs/guides/posthoc-mocap.mdx), try FreeMoCap. Its [Blender export guide](https://github.com/freemocap/freemocap/blob/main/freemocap-docs/docs/guides/blender-export.mdx) specifies MediaPipe and flags RTMPose 3D export as unavailable. Test a short export before recording a session.

**Independent comparison.** The [FreeMoCap validation set](https://github.com/freemocap/validation/blob/main/README.md) provides synchronized estimates from MediaPipe, RTMPose and ViTPose alongside marker-based Qualisys trajectories. Compare a whole control curve per take. Track step timing, knee bend, foot pitch, toe clearance and pelvic rise separately. Fixed limb lengths can improve one measure and degrade another. Check an untouched performer before promoting a method. Use [the dataset terms and credit](https://doi.org/10.5281/zenodo.23041223).

## Transfer and verify

With an animated source armature, match source and target poses, check scale and inspect the bone map in the [Rokoko Blender add-on](https://github.com/Rokoko/rokoko-studio-live-blender). Use [leg IK and a pole target](https://docs.blender.org/manual/en/dev/animation/constraints/tracking/ik_solver.html) to guide foot placement and knee direction. For [foot sliding](https://research.cs.wisc.edu/graphics/Papers/Gleicher/Mocap/cleanup.pdf), constrain the active patch and blend through release. On turns, check heading separately from drift. A stationary toe can be a pivot. With matched motion, check the change between the marks used for the correction. Keep the original when the gain is smaller than the marking uncertainty. Compare [weight transfer and counter-swing](../skills/cgpilot/references/motion/locomotion.md#walking) at speed, then [check the actual contact patch](../skills/cgpilot/references/motion/validation.md#motion-evidence) for sliding, gaps and penetration between keys. Keep inferred load separate from measured force.

## Record rights per file

[Sports2D](https://github.com/davidpagnon/Sports2D) and [Pose2Sim](https://github.com/perfanalytics/pose2sim) list BSD-3-Clause, [FreeMoCap](https://github.com/freemocap/freemocap) AGPL-3.0 and [Rokoko’s add-on](https://github.com/Rokoko/rokoko-studio-live-blender) LGPL-3.0. [RTMLib](https://github.com/Tau-J/rtmlib) lists Apache-2.0. Clear footage and weights separately. The [MediaPipe Full model card](https://huggingface.co/litert-community/MediaPipe-PoseLandmarker-Full) lists Apache-2.0 for that artifact. Verify [RTMPose checkpoint redistribution](https://github.com/open-mmlab/mmpose/issues/3062) before bundling any weights.
