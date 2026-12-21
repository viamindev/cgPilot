# Physical checks

## Motion evidence

Use one timeline per action. For matched FPS, axes and scale, run `motion_check.compare_tracks(reference, candidate, first=0)` on XYZ samples relative to the same support or joint. Compare RMS, peak frame and signed span changes per axis before and after each edit. Inspect the whole chain at the peak. Preserve timing differences. Measurements guide visual review. Label observed contact, inferred load and unknown forces separately. Plot supports and drives against world center of mass, velocity, braking and turning. Mark the frames where each limb or surface takes or releases weight. Check slip relative to moving supports and compare compression and recovery to the reference. Inspect sudden changes and fast passes between keys. Repeat after any pose, rig, cache, timing or FPS change.

From Blender with `scripts/` on the import path and `out` the evidence directory, sample the whole shot at delivery FPS. Supply `parts` as pairs of relative mass and evaluated world XYZ centers in metres per frame. Use trunk and limbs for bodies, distributed points for rotating parts. Supply `supports` as a list of observed supports or external drives per frame, empty in free flight. Record sources, approximations, coordinates and contact tolerances in `basis`. Give `gravity` as the world gravity vector in m/s². For each frame set `patches` to an entry of `(plane_z_m, contact_xy_points_m)` when the single-plane test below applies, otherwise `None`.

```python
import json, motion_check, self_contact

rate = scene.render.fps / scene.render.fps_base
trace = motion_check.dynamics(parts, supports, first=scene.frame_start,
    fps=rate, gravity_m_s2=gravity, basis=basis, patches=patches)
(out / "dynamics.json").write_text(json.dumps(trace), encoding="utf-8")
# For deformation, include custom meshes via objects=... when needed.
scan = self_contact.scan(scene, substeps=1)
(out / "self_contact.json").write_text(json.dumps(scan), encoding="utf-8")
```

Inspect every support interval in `dynamics.json`. Its peaks locate maximum acceleration, loss of speed per second, required force and turning moment per kg, and any distance outside the support area. Inspect continuous motion around each event. Judge each peak against the reference.

- **Weight.** Compare required non-gravity force per kg (acceleration minus gravity) with possible reactions and drives. In flight under gravity alone it approaches zero. Use `motion_check.support_point` only for a single horizontal support plane supplying the whole reaction without a roll or pitch couple. Measure the patch from actual contacts. `support_gap` compares the dynamic reaction with their convex hull. Zero gap still leaves friction and load sharing unresolved. Use separate evidence for feet, seat and grips on different surfaces.
- **Inertia.** Check the direction and duration of changes in linear and angular momentum through push, impact, braking and settling. Point masses omit spin within each segment. Check rotation separately. Verify noisy peaks over wider sample windows. Endpoints lack centered derivatives.
- **Self-contact.** Scan evaluated meshes within and across objects. Use render-equivalent modifiers, include every body and garment, increase `substeps` for fast passes. Triangles sharing a vertex are skipped within a mesh. Check folds, near misses, containment and external clearances separately. A clean scan never establishes loading.
- **Crossings.** Group candidate intervals by cause, including repeated events and contacts within one garment. Cover each group even when another pair has more hits. Inspect both sides before, at and after each peak. Show isolated full poses and close-ups with frame numbers in `self_contact_sheet.png`, including worst bends when clear. Distinguish intended seams, touch, compression and breakthroughs. Counts and dominant bone labels locate candidates only. Compare base and final deformation. Return binding errors to Rig and motion errors to Animation.

Send the timeline, assumptions and worst frames in both views to [motion review](../team.md#motion-review). Require separate decisions for each applicable check. Each `weight` and `inertia` decision cites a shot frame such as `f38` and what explains the change. Missing support evidence stays open. Repeat through release and the final hold.
