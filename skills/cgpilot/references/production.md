# Motion and efficient previews

Block poses and destination in scene units and seconds. Establish scale, clearance, direction, timing and holds. Check the closest view. Motivate camera motion and preserve approved poses.

## Weight and inertia

Check each moving subject and attachment during blocking, after changes and before sign-off. Sample the most demanding repeated use. Respect stylization.

1. Locate drive, load, pivot, grip and free end. Decide what stays rigid, yields, transfers contact or releases. Predict response to acceleration, impact, braking and recovery. A passive load may lag. A performer can anticipate.
2. Sample the evaluated support point in world space including rotation. Measure the free end relative to that support, removing rigid travel and camera motion. Preserve anchors and intentional gestures. Tune stiffness, damping, friction and travel limits. Add rebound only where justified.
3. Compare rest, strongest change and recovery at delivery speed. Check direction, time to peak, displacement, drift, residual velocity and several settled samples. Investigate reactions before their cause and oscillation during steady motion. A still establishes pose only.

### Estimate mass and rotation

Prefer measured mass. Otherwise estimate material volume × density, excluding voids and counting contents separately. Shell volume ≈ area × thickness. State bounds. With unknown construction use relative heft. Motion alone cannot establish mass.

Weight = mass × gravity. Locate the mass-weighted center. For a fixed axis, sum each central moment about a parallel axis plus mass × perpendicular distance². Moving a load outward demands more torque for the same acceleration. Preserve prescribed timing and check support effort.

Optional [motion_check.py](../scripts/motion_check.py) uses SI units. Call `mass_properties(parts, gravity_m_s2=g, pivot_m=p, axis=a)` with centers and pivot in one frame. Missing central inertia gives a lower bound. For one event use `response(support_m, free_local_m, fps=sample_rate)` with aligned, equally spaced positions from rest. Check rotating axes, noisy peaks, missing signals and overlapping events before interpreting lag.

## Contact that survives revisions

Derive reactions from the moving footprint and current surface. Separate solid support from responsive layers. Keep live controls where practical. For stateful simulations record cache inputs and restart comparisons consistently.

- Test hit, clean miss, moved hit and restored path. On a miss, existing trails can decay while independent motion continues. Recheck after load, path, support, timing or FPS changes through the final hold, including dependent sound.
- Vehicles — Measure wheelbase, track and radius. Steer by curvature, turn the inner wheel more and roll each wheel by its travel. Sample support per wheel. Limit suspension and check slip, clearance and drift.
- Wind — Share a spatially delayed field. Anchor roots and vary response with exposure, mass, stiffness and drag. Prefer simple controls until simulation earns its cost.

Test off, peak, seeks and repeat evaluation. Use measurements and the shortest approved playback at target FPS. For viewport-only work honor engine restrictions. Document display approximations and open shading or motion checks.
