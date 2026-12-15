# Motion and efficient previews

## Cost of a change

Identify dependencies first. A road edit can affect four tire contact patches, suspension, roll, wheel visibility and puddles. A wall fixture can affect visible filaments, spill, halo and nearby reflections. Run the cheapest relevant checks first. Avoid regenerating the library, forest, rig or full video for a local detail.

On a low-memory laptop, use one Blender process. Inspect unique mesh data, decoded texture sizes, subdivision levels and competing applications. A single 4096² RGBA8 map takes about 64 MiB before mip levels and copies. First reduce inconspicuous textures, hide distant detail for navigation and instance repeating elements. Keep the hero source intact. CPU thread limits do not cap GPU memory. Start a heavy check on a constrained laptop with a small region and one thread. Monitor memory pressure. Avoid persistent changes to global preferences.

## Believable movement

- Block the destination, poses, path and pace in meters and seconds. Check clearance, direction changes and a complete stop. Add load transfer, lag and settling next. Use subtle camera shake only when motivated. Set its amplitude in screen pixels and preserve the pose of an approved reference frame.
- For vehicles, use measured wheelbase, track and radius. Steering follows curvature, with the inside wheel turning more. Compute rotation from each wheel's travel. Sample support on the solid ground under water, constrain suspension travel and smooth the body response. Check each axle, slip, turn clearance and drift after stopping. Recompute affected keys after changing the path, speed, radius or terrain.
- Use one wind field with spatial delays and material-specific inertia. Anchor roots and attachments. Thin fabric responds before heavy panels. Separate movable litter from heavy wet objects. Start with keys, instances and local deformation. Introduce simulation when simpler controls cannot produce the required behavior.
- Group related effects under named controls with a useful off state. Check zero, peak, backward seeks, repeated evaluation of one frame, start, stop and closest approach. Use caches for history-dependent simulations. For short deterministic shots, check all frames numerically without producing images.

## Pick the least expensive adequate evidence

| Question | Evidence |
|---|---|
| Are files, geometry and controls intact? | Dependencies, packing, dimensions, drivers, clearances and key poses. For alternate looks compare only the geometry and curves intended to match. |
| Does the staging read? | The same main-camera frame and a side or close view in Solid. |
| Do weight, pace and flicker work? | A short range around the event at target FPS. Check direction, phase and reverse seeking. |
| Do PBR, paint, glass and lighting work? | When authorized, inspect neutral lighting and one shaded region before final lighting. Under a Solid-only constraint, mark these questions unverified. |
| Is the shot ready to deliver? | Capture the requested range after related changes. Verify dimensions, orientation, FPS, duration and decoding. Review opening, transitions, contact and final stop. |

For a viewport-only request, use Solid and respect restrictions on sound, engines and versions. When render engines are forbidden, avoid Material Preview and Rendered modes too. Keep approximations such as vertex colors distinct from the final materials. Identify the actual viewing mode in reviews.

## Stream sequential footage

The optional scripts/preview.py helper needs ffmpeg with libx264 and ffprobe on the PATH visible to Blender. It accepts completed RGBA8 buffers and never launches Blender. Check a short sample and orientation first. Add the scripts directory to Python's import path, then use the helper in the capture script.

```python
from fractions import Fraction
from preview import preview

fps = Fraction(scene.render.fps, 1) / Fraction(str(scene.render.fps_base)).limit_denominator(10000)
with preview(output_mp4, width, height, fps, len(frames)) as put:
    for index, frame in enumerate(frames):
        rgba = read_solid_rgba(frame)
        put(index, rgba)
```

Supply your own `read_solid_rgba` function. In interactive Blender, use a VIEW_3D context, hidden overlays, SOLID and a reusable GPUOffScreen. Update the frame and dependency graph, then calculate view and projection from the current camera including animated lens settings. After draw_view3d, read RGBA UBYTE into a contiguous buffer. This needs a graphics context. Avoid a second Blender process on an already loaded laptop. Restore the user's frame, settings and camera, free the buffer and leave their window open.

The default assumes a bottom-up GPU buffer. Use `bottom_up=False` for top-down frames. For each clip choose a new local .mp4 path in the same [review batch](review.md). Output is silent and requires even dimensions. Missing, unordered or incorrectly sized frames prevent publication. Verify full decoding for delivery. For ranges likely to change repeatedly, consider short lossless segments with frame and dependency labels. Avoid multiple generations of lossy encoding.
