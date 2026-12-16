# Motion and efficient previews

Use the [project render target](rendering.md) for every host and engine. Plan [source passes and compositing outputs](layout.md#render-and-compositing-handoff) before any production run. Keep an authorized viewport review independent of the final render profile.

## Cost of a change

Identify dependencies first. A road edit can affect four tire contact patches, suspension, roll, wheel visibility and puddles. A wall fixture can affect visible filaments, spill, halo and nearby reflections. Run the cheapest relevant checks first. Avoid regenerating the library, forest, rig or full video for a local detail.

On a low-memory laptop, use one production session. Inspect unique mesh data, decoded texture sizes, subdivision levels and competing applications. A single 4096² RGBA8 map takes about 64 MiB before mip levels and copies. First reduce inconspicuous textures, hide distant detail for navigation and instance repeating elements. Keep the hero source intact. CPU thread limits do not cap GPU memory. Start a heavy check on a constrained laptop with a small region and one thread. Monitor memory pressure. Avoid persistent changes to global preferences.

## Believable movement

- Block the destination, poses, path and pace in meters and seconds. Check clearance, direction changes and a complete stop. Add load transfer, lag and settling next. Use subtle camera shake only when motivated. Set its amplitude in screen pixels and preserve the pose of an approved reference frame.
- For vehicles, use measured wheelbase, track and radius. Steering follows curvature, with the inside wheel turning more. Compute rotation from each wheel's travel. Sample support on the solid ground under water, constrain suspension travel and smooth the body response. Check each axle, slip, turn clearance and drift after stopping. After changing the path, speed, radius or terrain, [verify the affected contacts](#contact-that-survives-revisions).
- Use one wind field with spatial delays and material-specific inertia. Anchor roots and attachments. Thin fabric responds before heavy panels. Separate movable litter from heavy wet objects. Start with keys, instances and local deformation. Introduce simulation when simpler controls cannot produce the required behavior.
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
| Do weight, pace and flicker work? | A short range around the event at target FPS. Check direction, phase and reverse seeking. |
| Do PBR, paint, glass and lighting work? | When authorized, inspect neutral lighting and one shaded region before final lighting. Under a flat-shading constraint, mark these questions unverified. |
| Is the shot ready to deliver? | Capture the requested range after related changes. Verify dimensions, orientation, FPS, duration and decoding. Review opening, transitions, contact and final stop. |

For viewport-only requests, use the lightest approved display mode and the native capture tool. When render engines are forbidden, avoid any mode that invokes one. Preserve the active frame and display settings. Report the actual viewing mode, color approximations and unverified effects.

For compositing, check plate dimensions, frame numbering, missing frames, alpha convention, grain and display transform on representative frames. For motion graphics, check typography, safe areas, holds and easing at delivery size and speed. Use the artist's approved color pipeline across stages.

For [Blender viewport captures](blender.md), use the host-specific instructions. Other applications can supply ordered RGBA8 buffers to `scripts/preview.py` or export a native playblast. The helper is an encoder. It needs FFmpeg with libx264 and ffprobe on PATH and never launches a renderer.
