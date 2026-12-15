# Blender production

Use Blender first for an unassigned new 3D scene when available. Verify the active file, version, scene, camera and available connection. Use an authorized live bridge or Blender Python for edits. Never open a second heavy copy of a live project to make a preview.

## Match, link and save

- Project visible points with `world_to_camera_view(scene, camera, point_world)` and compare `(x, 1-y)` to top-left landmarks. Account for crop and sensor fit. Check [camera controls](https://docs.blender.org/manual/en/latest/render/cameras.html) and [motion blur](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html) as needed.
- Follow the [layout](layout.md). For new scenes, use `Scenes/<name>.blend`. Preserve existing `Decisions` text blocks as the authoritative project record if already in use. For unfamiliar files, disable auto-execution. Check linked libraries and missing data.
- Add the active skill's `scripts/` directory to the import path. Construct `Project` immediately after confirming the active master and before editing. For a new file, start from an untitled session with an unused path. Save before assigning relative links.
- For an existing local dependency in a saved scene, prefix the result of `project.relative(path)` with `//`. Verify with `bpy.path.abspath` relative to the owning library. Preserve existing packed assets and sequence tokens.
- Save verified changes through `Project.save()`. It validates the active file and disk stamp, requests one rotating `.blend1` recovery copy, then restores the previous save preference. Reconcile conflicting edits before proceeding.

```python
from project import Project

project = Project(master_path)
# Edit and verify the intended scene.
project.save()
```

Use [shared review batches](review.md) for stills and clips. For a viewport-only request on constrained hardware choose Solid. If render engines are forbidden, keep Material Preview and Rendered modes off. Inspect PBR response only in a permitted shaded view.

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
