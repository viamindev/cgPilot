# Motion and efficient previews

Use the [project render target](rendering.md) for every host and engine. Plan [source passes and compositing outputs](layout.md#render-and-compositing-handoff) before any production run. Keep an authorized viewport review independent of the final render profile.

## Cost of a change

Identify dependencies first. A road edit can affect four tire contact patches, suspension, roll, wheel visibility and puddles. A wall fixture can affect visible filaments, spill, halo and nearby reflections. Run the cheapest relevant checks first. Avoid regenerating the library, forest, rig or full video for a local detail.

On a low-memory laptop, use one production session. Inspect unique mesh data, decoded texture sizes, subdivision levels and competing applications. A single 4096² RGBA8 map takes about 64 MiB before mip levels and copies. First reduce inconspicuous textures, hide distant detail for navigation and instance repeating elements. Keep the hero source intact. CPU thread limits do not cap GPU memory. Start a heavy check on a constrained laptop with a small region and one thread. Monitor memory pressure. Avoid persistent changes to global preferences.

## Weight and inertia

Account for each moving subject and its attachments. Group identical background motion and check the most demanding placement. Focus calculations on choices that affect timing, contact or the visible result.

1. **Find the load.** Identify what drives the motion, what carries the load, where the mass sits and which parts can move relative to one another. Mark the actual support, pivot or grip and the free end. Decide what stays rigid, what yields, and when contact transfers or breaks. For graphic or stylized motion, define the intended sense of weight from the brief.
2. **Estimate the response.** Check scale, gravity and time units. Use [mass properties](#estimate-mass-and-rotation) when the inputs support a calculation. Predict the direction of load transfer and the response to a start, turn, impact, release or stop. A character can brace before lifting. A passive load can trail an accelerating support and continue after it slows. A bolted part should follow its mount exactly.
3. **Drive the right point.** Sample the evaluated motion at the attachment in world space, including rotation of its support. A hinge can stay still while the outer edge accelerates. Measure the free end relative to the moving support so camera motion and rigid travel cancel. Preserve planted contacts and deliberate gestures. Use stiffness, damping, friction and joint limits to shape the response. Add rebound only where the material and restraint allow it.
4. **Verify the event.** Compare a quiet interval, the strongest change and the recovery at target speed in the shot camera. Check the direction, time to peak, excursion, contact drift and residual motion. Investigate rigid tracking where a loose part should yield, moving anchors, pre-impact reactions without a cause, and repeated oscillation on steady motion. Judge the visible effect at delivery size. A still can establish contact. Leave timing open until motion evidence is available.

Drive secondary motion from the source event. After a load, path, support, speed or frame-rate change, refresh affected responses and [recheck contact](#contact-that-survives-revisions). Compare the original event, a moved or removed event and the restored version when feasible. Independent acting should survive. Use seconds for timing and recheck continuity across cuts. Avoid a fixed delay, shake or spring on every object.

### Estimate mass and rotation

Prefer a measured mass in kg. Otherwise estimate each part as density in kg/m³ times actual material volume in m³. For a thin shell use surface area times thickness, count contents separately and exclude voids. Mark estimates and test plausible bounds when they change a decision. If construction is unknown, describe relative heft and compare motion references. A trajectory alone cannot establish mass.

- Gravitational weight in newtons is mass times the scene's gravity magnitude. Under the same net force, greater mass reduces acceleration. Free fall under gravity alone has the same acceleration for different masses.
- Locate the combined center of mass from the mass-weighted part centers. For a fixed axis, sum each part's central moment about a parallel axis plus its mass times the squared perpendicular distance to the axis. Moving a load farther from a hinge reduces angular acceleration under the same net torque. With a prescribed trajectory, the required torque changes. Preserve approved timing and look for the extra effort in the drive, support or performer.

The optional [motion helper](../scripts/motion_check.py) uses standard Python and reads no scene files. With the skill's `scripts/` on the Python path, supply part centers and pivot in one coordinate system. The central moment is in kg·m². If any central moment is missing, the offset term alone is a lower bound and the full moment stays unknown.

```python
from motion_check import mass_properties, response

load = mass_properties(
    [dict(mass_kg=2, center_m=(0.5, 0, 0), central_inertia_kg_m2=0.1)],
    gravity_m_s2=9.81, pivot_m=(0, 0, 0), axis=(0, 0, 1),
)  # 19.62 N and 0.6 kg·m² about the hinge
```

For estimated parts, replace `mass_kg` with `volume_m3` and `density_kg_m3`. Omit the pivot and axis for weight alone.

For one isolated event, call `response(support_m, free_local_m, fps=sample_rate)`. Supply aligned, evenly spaced positions in meters starting from a resting pose. Use the actual samples per second. Choose a world axis for the support and a corresponding local axis for the free point, with scale removed. Inspect the full transforms if the axes turn appreciably.

- Compare signed peak acceleration and displacement. The time between absolute peaks can be zero or negative and is undefined when either signal is absent. Check for overlapping events and noise before interpreting peaks.
- Inspect both final offset and velocity over the last interval. Passing through the resting pose at speed can look like a stop in a still. Confirm settling over several samples.

## Believable movement

- Block the destination, poses, path and pace in meters and seconds. Check clearance, direction changes and the intended end state. Use subtle camera shake only when motivated. Set its amplitude in screen pixels and preserve the pose of an approved reference frame.
- For vehicles, use measured wheelbase, track and radius. Steering follows curvature, with the inside wheel turning more. Compute rotation from each wheel's travel. Sample support on the solid ground under water, constrain suspension travel and smooth the body response. Check each axle, slip, turn clearance and drift after stopping. After changing the path, speed, radius or terrain, [verify the affected contacts](#contact-that-survives-revisions).
- Use one wind field with spatial delays. Anchor roots and attachments. Compare exposed area, mass per area, stiffness and drag before timing the response. Separate movable litter from heavy wet objects. Start with keys, instances and local deformation. Introduce simulation when simpler controls cannot produce the required behavior.
- Group related effects under named controls with a useful off state. Check zero, peak, backward seeks, repeated evaluation of one frame, start, stop and closest approach. Use caches for history-dependent simulations. For short deterministic shots, check all frames numerically without producing images.

## Contact that survives revisions

For frequently edited motion, derive contact from the moving footprint and the surface it meets. Sample solid support separately from any layer that triggers a response. A boot can rest on a step while disturbing a dust layer. Keep the source motion editable. If live evaluation exceeds the playback budget, cache the result and record which inputs invalidate it.

Test the original contact, a clean miss, a new contact elsewhere and a return to the original path. On a miss, expect no new contact effects. Independent motion should continue. Allow existing trails to decay. For stateful simulations, restart each comparison from the same initial state. Restoring the path should reproduce the original contact timing.

When a stop or hold changes, check dependent cues and background motion through the new end. Time reactions relative to the event when they should follow it. Keep deliberately timed editorial beats independent.

## Pick the least expensive adequate evidence

| Question | Evidence |
|---|---|
| Are files, geometry and controls intact? | Dependencies, packing, dimensions, drivers, clearances and key poses. For alternate looks compare only the geometry and curves intended to match. |
| Does the staging read? | The same main-camera frame and a side or close view in a lightweight viewport. |
| Do [weight and inertia](#weight-and-inertia) read? | Compare support and free motion over the same short interval. Reuse an existing clip or approved viewport capture at target speed. Record what the measurements and playback each establish. |
| Do pace and flicker work? | Inspect the affected interval at target FPS. Check phase, continuity and reverse seeking. |
| Do PBR, paint, glass and lighting work? | When authorized, inspect neutral lighting and one shaded region before final lighting. Under a flat-shading constraint, mark these questions unverified. |
| Is the shot ready to deliver? | Capture the requested range after related changes. Verify dimensions, orientation, FPS, duration and decoding. Review opening, transitions, contact and final stop. |

For viewport-only requests, use the lightest approved display mode and the native capture tool. When render engines are forbidden, avoid any mode that invokes one. Preserve the active frame and display settings. Report the actual viewing mode, color approximations and unverified effects.

For compositing, check plate dimensions, frame numbering, missing frames, alpha convention, grain and display transform on representative frames. For motion graphics, check typography, safe areas, holds and easing at delivery size and speed. Use the artist's approved color pipeline across stages.

For [Blender viewport captures](blender.md), use the host-specific instructions. Other applications can supply ordered RGBA8 buffers to `scripts/preview.py` or export a native playblast. The helper is an encoder. It needs FFmpeg with libx264 and ffprobe on PATH and never launches a renderer.
