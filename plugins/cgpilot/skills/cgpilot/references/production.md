# Motion and efficient previews

Establish scale, direction, destination, clearance and timing in scene units and seconds. Check the closest view. Motivate camera motion and preserve approved poses and holds.

## Motion references

Every movement starts from real reference: people, animals, vehicles and machines alike. Use matching approved footage or [search online](team.md#motion-references) where permitted. For human motion, search [Endless Reference](https://www.youtube.com/channel/UCRvspTjApofA2Yg3i10gTdQ) first. Use other sources for a closer match or missing angles. Prefer continuous real-time video showing supports. Match action, intent, build, pace, load and terrain. For animals match species and gait. For machines add drawings or specifications of the real part. Use similar actions for missing phases. Stylized motion needs an intent reference or written assumptions the artist approves.

1. Watch the full action, then step through transitions. [Record](../assets/PROJECT.md) source, interval and playback speed. Check cuts and retiming. Use timed frames if needed. Flag inferred transitions. Treat timing from stills or unknown speeds as provisional.
2. Mark anticipation, contact, loading, push-off, release and settling in seconds. Distinguish visible contact from inferred weight transfer. Track footfall order and how the pelvis and torso accelerate relative to supports. Account for camera motion.
3. Record source, interval, real playback speed and events in seconds mapped to shot frames in the stage's `reference.md`. Before blocking, send it with the reference frames to the [Motion Reviewer](team.md#motion-review). Block only after `KEEP | reference: <action>`. A NEEDS EVIDENCE reply carries a reference request for Scout.
4. Map events to shot FPS. Block root travel and planted contacts first. Adapt spine and limb rotations, arcs and lag to the rig. Compare a short preview with the reference at delivery speed for joint sequence, [inertia](#weight-and-inertia) and recovery.

## Anatomy and joint limits

Check at blocking, after changes and before approval, including stills. [Review](team.md#motion-review) the hardest pose and transitions. Match references to species, build, action and intended stylization.

1. Trace the spine and relevant joint chains through each contact. Check side, proportions, axes and bend direction. Verify palm, thumb and knuckles. Separate forearm twist from wrist flexion and lateral deviation. For animals match joint order, gait and weight-bearing surfaces.
2. On editable rigs verify or set reversible limits per local axis from neutral. Source anatomical ranges, label estimates and separate action-specific limits. Test both sides through combined rotations, overreach and return. Move the body or target when reach runs out.
3. Check [skin weights](#skin-weights) on rig changes or suspect deformation. Inspect the deformed mesh from the shot and a second angle. After IK, retargeting and secondary motion, check critical joints against limits, including between keys. Look for flips, unintended stretch and collapse.
4. Track contact patches relative to their supports through loading and release. Distinguish intended roll, slide or compression from gaps, drift and penetration. Check the entire limb and carried objects against nearby obstacles. Sample close passes more densely. Block with true-scale proxies, then verify final surfaces.

Report the worst frame and deviation. Fix and recheck the transition before proceeding.

## Mechanisms

Check vehicles, doors, steering, suspension, gears and machines at rigging, after changes and before approval. Use the real object's drawings, manuals or footage from [Scout](team.md#motion-references).

1. Place each pivot where the real part turns and align its axis. Parent parts so children follow their drivers. Bind rigid parts rigidly and keep skinning for parts that really flex, such as rubber boots, cables and seals.
2. Drive linked parts from one control where the real mechanism does: steering from the wheel, wheel spin from travel, pistons from the crank. Keep ratios and alignment through the full travel.
3. Set end stops from the real range. Test both extremes, combined motion and return. Check clearances against nearby parts, bodies and the ground, sampling close passes densely.

Report the worst frame, part and deviation. Fix and recheck the travel before proceeding.

## Skin weights

On new, imported or edited rigs, inspect bone influences and corrective masks around affected joints, including skinned clothing. Check for unweighted vertices, stray influences and abrupt falloff. Where normalization applies, run [preflight.weights](../scripts/preflight.py) on active deform weights. Use `ranges` for measured joint angles and signed gaps against approved tolerances. Report sample coverage. Follow soft tissue transitions and preserve rigid attachments.

Compare base skinning with the final surface up close at rest, through combined bend and twist, and on release. Check both views between keys for pinching, sliding and lost volume. Isolate the responsible layer, adjust locally and recheck adjacent poses and loaded contacts.

For stiff clothing, check fit, bending room, weights and mesh density before adding dynamics or detail. Separate anchors from free panels.

## Weight and inertia

Check each moving subject and attachment during blocking, after changes and before sign-off. Sample the most demanding repeated use. Respect stylization.

1. Locate drive, load, pivot, grip and free end. Decide what stays rigid, yields, transfers contact or releases. Predict response to acceleration, impact, braking and recovery. A passive load may lag. A performer can anticipate.
2. Sample the evaluated support point in world space including rotation. Measure the free end relative to that support, removing rigid travel and camera motion. Preserve anchors and intentional gestures. Tune stiffness, damping, friction and travel limits. Add rebound only where justified.
3. Compare rest, strongest change and recovery at delivery speed. Check direction, time to peak, displacement, drift, residual velocity and several settled samples. Investigate reactions before their cause and oscillation during steady motion. A still establishes pose only.

For cloth, match fold travel, depth and settling to footage under load and release. Isolate lag in matched Solid playback by switching only that layer to instant response. Track the same surface points in support space.

### Estimate mass and rotation

Prefer measured mass. Otherwise estimate material volume × density, excluding voids and counting contents separately. Shell volume ≈ area × thickness. State bounds. With unknown construction use relative heft. Motion alone cannot establish mass.

Weight = mass × gravity. Locate the mass-weighted center. For a fixed axis, sum each central moment about a parallel axis plus mass × perpendicular distance². Moving a load outward demands more torque for the same acceleration. Preserve prescribed timing and check support effort.

Optional [motion_check.py](../scripts/motion_check.py) uses SI units. Call `mass_properties(parts, gravity_m_s2=g, pivot_m=p, axis=a)` with centers and pivot in one frame. Missing central inertia gives a lower bound. For one event use `response(support_m, free_local_m, fps=sample_rate)` with aligned, equally spaced positions from rest. Check rotating axes, noisy peaks, missing signals and overlapping events before interpreting lag.

## Contact that survives revisions

Derive reactions from the moving footprint and current surface. Separate solid support from responsive layers. Keep live controls where practical. For bakes record inputs, FPS, vertex order, relative path and rebuild steps. Verify the evaluated surface after moving and reloading the cache.

- Test hit, clean miss, moved hit and restored path. On a miss, existing trails can decay while independent motion continues. Recheck after load, path, support, timing or FPS changes through the final hold, including dependent sound.
- Vehicles — Measure wheelbase, track and radius. Steer by curvature, turn the inner wheel more and roll each wheel by its travel. Sample support per wheel. Limit suspension and check slip, clearance and drift.
- Cloth — Profile one demanding frame with all modifiers and thickness. If memory spikes, revert and test locally. List actual contact pairs, including self-contact, adjacent garments, body and surroundings. Check each independently from both sides before and after fixes, through all cycles and settling. Distinguish intended hidden overlaps from visible breakthroughs. Sample fast passes at subframes, report sampling limits and fix recurring faults at their source.
- Wind — Share a spatially delayed field. Anchor roots and vary response with exposure, mass, stiffness and drag. Prefer simple controls until simulation earns its cost.

Test off/on, peak, seeks and repeat evaluation. Use measurements and the shortest approved playback at target FPS. For viewport-only work honor engine restrictions. Document display approximations and open shading or motion checks.
