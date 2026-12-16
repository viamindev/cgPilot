# Blender production

Use Blender first for an unassigned new 3D scene when available. Verify the active file, version, scene, camera and available connection. Use an authorized live bridge or Blender Python for edits. Never open a second heavy copy of a live project to make a preview.

## Match, link and save

- Project visible points with `world_to_camera_view(scene, camera, point_world)` and compare `(x, 1-y)` to top-left landmarks. Account for crop and sensor fit. Check [camera controls](https://docs.blender.org/manual/en/latest/render/cameras.html) and [motion blur](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html) as needed.
- Follow the [layout](layout.md). For a shared master, use `Scenes/<name>.blend`. For independent shots, use `Scenes/<ID>/<name>.blend`. Preserve existing `Decisions` text blocks as the authoritative project record if already in use. For unfamiliar files, disable auto-execution. Check linked libraries and missing data.
- Add the active skill's `scripts/` directory to the import path. Construct `Project` immediately after confirming the active master and before editing. For a new file, start from an untitled session with an unused path. Save before assigning relative links.
- For an existing local dependency in a saved scene, prefix the result of `project.relative(path)` with `//`. For example, a shot under `Scenes/SH020/` resolves shared inputs via `//../../Assets/`. Verify with `bpy.path.abspath` relative to the owning library. Preserve existing packed assets and sequence tokens.
- Save verified changes through `Project.save()`. It validates the active file and disk stamp, requests one rotating `.blend1` recovery copy, then restores the previous save preference. Reconcile conflicting edits before proceeding.

```python
from project import Project

project = Project(master_path)
# Edit and verify the intended scene.
project.save()
```

Use [shared review batches](review.md) for stills and clips. For a viewport-only motion check on constrained hardware choose Solid. If render engines are forbidden for all output, keep Material Preview and Rendered modes off and leave material review pending.

## Cycles quality profile

Use the [project-wide render workflow](rendering.md) first. Use the existing approved native settings where available. For a new Cycles baseline, [cycles_profile.py](../scripts/cycles_profile.py) offers **Balanced v1**. The production defaults below are recommendations, independent of viewport and review capture settings.

| Control | Starting value |
| --- | --- |
| [Adaptive sampling](https://docs.blender.org/manual/en/5.3/render/cycles/render_settings/sampling.html) | Minimum 8, maximum 64, noise threshold 0.02 |
| Denoising | OpenImageDenoise, accurate prefilter, color, albedo and normal |
| [Performance](https://docs.blender.org/manual/en/5.3/render/cycles/render_settings/performance.html) | 512 px tiles, persistent data off |
| Execution | Preserve the device and thread policy by default. On an explicitly constrained CPU setup use CPU rendering, CPU denoising and at most two render threads. |

The tile setting controls render regions. It cannot cap total memory. Check tiling support in the installed version, scene time limits, enabled layer sample overrides and launch options. Tune the starting values only from evidence. Check foliage transparency, fine highlights, motion stability and the cost of passes before queueing.

With the skill's `scripts/` directory on the import path in Blender, inspect a shot without writing anything.

```python
import bpy
import cycles_profile

scene = bpy.context.scene
print(cycles_profile.audit(scene, constrained=True))
```

For an explicitly editable shot with the chosen profile, use the same resource option in both calls. Omit `constrained=True` to preserve the current device policy.

```python
cycles_profile.apply(scene, status="editable", constrained=True)
assert not cycles_profile.audit(scene, constrained=True)
```

The helper changes the specified scene in memory only. It rejects a different engine, a non-editable data block, a truthy `cgpilot_locked` scene property or a missing editable status. Read the actual shot register first. The helper cannot infer artist approval from a filename or note. It never sets passes, color, framing, motion blur, ray depth, animation or paths, never saves and never starts rendering. Save separately only when the assignment includes the scene edit. For Eevee and other engines use their own controls.

## Asset inspection

For [individual model stills](review.md#standalone-asset-stills), render a single frame with the production engine. Default to Cycles when the engine is undecided. Match the production color transform, output pixel density, final sampling quality, denoising and render-level modifiers. Verify texture paths, UVs and normal color spaces. Check the actual beauty for loss of fine detail.

On limited hardware, isolate only the asset, its contacts, light sources and relevant reflection context. Use a temporary in-memory view or append the necessary objects from the saved master into an empty session. Check dependencies and visibility. Do not load a duplicate full scene. Keep original cameras, frame, output, passes, material assignments and master files intact. Inspect a render region at full quality when the whole asset would exceed the budget.

Use Render Image or `bpy.ops.render.render(write_still=True)` with a separate still destination. Verify the engine, file, dimensions and sample settings. Record exceptions and include the actual render in the independent review.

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
