# Motion

Establish scale, direction, destination, clearance and timing in scene units and seconds. Check the closest view. Motivate camera motion and preserve approved poses and holds.

## Motion references

Start footage searches, including extra angles, on [Endless Reference](https://www.youtube.com/channel/UCRvspTjApofA2Yg3i10gTdQ). Open the clip and log results in `reference.md`. A listing proves nothing. If blocked, ask the artist to show the linked interval and missing view. If unavailable, record the gap and [search elsewhere](../team.md#motion-references). Keep suitable artist footage.

Match build, action, load, terrain and visible supports. Match animal species and gait. Add specifications for mechanisms. Stylization needs an intent reference or approved assumptions.

Watch continuously, then step transitions. Check cuts, retiming and camera motion. Unknown speed supports phase order only. Verify pace independently. [Record](../../assets/PROJECT.md) source, interval, real speed and events in seconds mapped to shot frames in `reference.md`. Mark anticipation, footfalls, loading, push-off, release and settling. Separate observed contact from inferred load.

Send frames and notes to [Motion Reviewer](../team.md#motion-review). Relay gaps to Scout. After `KEEP | reference: <action>`, block root and supports. Adapt spine, arcs and lag. Compare joint sequence and recovery at delivery speed.

## Weight and inertia

Start with each moving subject's mass, supports and momentum. Record [motion evidence](validation.md#motion-evidence) at blocking, after changes and before sign-off. Respect stylization.

Trace each handoff from approach through first touch, loading, unloading, release and recovery. Match the reference in seconds. Show what accelerates the mass, what catches or redirects it and when. A light touch alone proves no load. A moving center can leave the support area. Check the incoming velocity, turning momentum and next support. Evaluate the return action independently.

1. Locate drive, load, pivot, grip and free end. Decide what stays rigid, yields, transfers contact or releases. Predict response to acceleration, impact, braking and recovery. A passive load may lag. A performer can anticipate.
2. Sample the evaluated support point in world space including rotation. Measure the free end relative to that support, removing rigid travel and camera motion. Preserve anchors and intentional gestures. Tune stiffness, damping, friction and travel limits. Add rebound only where justified.
3. Compare rest, strongest change and recovery at delivery speed. Check direction, time to peak, displacement, drift, residual velocity and several settled samples. Investigate reactions before their cause and oscillation during steady motion. A still establishes pose only.

### Estimate mass and rotation

Prefer measured mass. Otherwise estimate material volume × density, excluding voids and counting contents separately. Shell volume ≈ area × thickness. State bounds. With unknown construction use relative heft. Motion alone cannot establish mass.

Weight = mass × gravity. Locate the mass-weighted center. For a fixed axis, sum each central moment about a parallel axis plus mass × perpendicular distance². Moving a load outward demands more torque for the same acceleration. Preserve prescribed timing and check support effort.

Optional [motion_check.py](../../scripts/motion_check.py) uses SI units. Call `mass_properties(parts, gravity_m_s2=g, pivot_m=p, axis=a)` with centers and pivot in one frame. Missing central inertia gives a lower bound. For one event use `response(support_m, free_local_m, fps=sample_rate)` with aligned, equally spaced positions from rest. Check rotating axes, noisy peaks, missing signals and overlapping events before interpreting lag.

## Contact that survives revisions

Derive reactions from the moving footprint and current surface. Separate solid support from responsive layers. Keep live controls where practical. For bakes record inputs, FPS, vertex order, relative path and rebuild steps. Verify the evaluated surface after moving and reloading the cache.

- Test hit, clean miss, moved hit and restored path. On a miss, existing trails can decay while independent motion continues. Recheck after load, path, support, timing or FPS changes through the final hold, including dependent sound.
- Wind — Share a spatially delayed field. Anchor roots and vary response with exposure, mass, stiffness and drag. Prefer simple controls until simulation earns its cost.

Test off/on, peak, seeks and repeat evaluation. Use measurements and the shortest approved playback at target FPS. For viewport-only work honor engine restrictions. Document display approximations and open shading or motion checks.
