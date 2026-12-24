# Blender

## Connect

Drive Blender from a [local session](method.md#run-local). Connect through the community [MCP for Blender](https://pypi.org/project/mcp-for-blender/) server and its add-on on port 9876, which the skill's scripts also use. Blender's own MCP server uses the same port, so enable one of them. On connection or recovery, check `get_addon_status` and `get_scene_info`, then confirm the active file, scene, camera, unsaved work and linked libraries. Disable auto-execution on unfamiliar files. Keep one heavy session.

Use one `execute_blender_code` call for a bounded [batch](method.md#mcp-sessions-and-batches). For example, verify the scene and collection, try several instances on a local copy, update the view layer and capture the test frame. Restore temporary frame, visibility and view settings in `finally`. Keep the trial isolated from shared data. For long work, split at verifiable checkpoints. Reopen files for persistence or relinking checks when needed.

## Fast loop

Each MCP call costs a model turn, and a remote client adds a network round trip. Keep the lead's client on the machine that runs Blender. Where the client lacks a code mode, run a whole batch from one shell call with [blender_batch.py](../scripts/blender_batch.py). It talks to the same addon server as the MCP client and puts the skill's `scripts/` on Blender's path.

```sh
python3 scripts/blender_batch.py launch "$ROOT/Scenes/SH010.blend"   # opens Blender, waits for the addon server
python3 scripts/blender_batch.py run edit.py --snap "$ROOT/Cache/try.png" --engine workbench --compare "$ROOT/References/ref.jpg"
```

`run` executes the file in the live scene and stops on the first error. `--snap` then renders the scene camera at `--size` pixels on its longest side and restores engine, samples, size, path, image format and camera. `--compare` writes `try_vs_ref.png` and `try_vs_ref_overlay.png`. Read the first, and the overlay only to check alignment. `sheet out.png a.png b.png` tiles variants or angles into one image. Use MCP `look` at 512 px for quick viewport checks and the final renderer for evidence.

## Match, link and save

- Compare top-left landmarks with `(x, 1-y)` from `world_to_camera_view`. Account for sensor fit and crop.
- Put the skill's `scripts/` on the Python path. Construct `Project(master_path)` from [project.py](../scripts/project.py) before editing. For a new master start untitled at an unused path. Save before relative linking.
- Prefix `project.relative(path)` with `//`. Verify with `bpy.path.abspath` relative to the owning library. Preserve packed media and sequence tokens.
- `project.save()` checks the open file and disk stamp, requests one rotating backup and restores preferences. Reconcile conflicts first.

## Cycles quality profile

Use the [shared render target](rendering.md). For new Cycles work [Balanced v1](../scripts/cycles_profile.py) starts at 8–64 adaptive samples, 0.02 noise, OpenImageDenoise with albedo and normal, 512 px tiles and persistent data off.

```python
import cycles_profile
print(cycles_profile.audit(scene))
```

Only for an authorized editable scene use `cycles_profile.apply(scene, status="editable")`, then repeat the audit. Add `constrained=True` to both calls only for CPU rendering and denoising with at most two render threads. Otherwise preserve device policy. Check shot locks separately. These calls neither save nor render.

## Asset inspection

For [studio stills](review.md#standalone-asset-stills) use the production engine, defaulting to Cycles if undecided. Isolate in memory with contact, reflection context and real modifiers. Check beauty. Restore cameras, paths, passes, visibility and frame.

## Stream sequential footage

For engine-free capture use Solid, hidden overlays, a VIEW_3D context and a reusable GPUOffScreen. Update frame, dependency graph and camera projection each step. After draw_view3d read contiguous RGBA UBYTE. Restore state and free the buffer.

[preview.py](../scripts/preview.py) takes ordered RGBA8 frames, even dimensions, exact FPS and count. Set `bottom_up=False` for top-down input. FFmpeg/libx264 encodes a silent MP4. `verify_preview` checks metadata and decodes every frame with ffprobe. [Review playback](review.md#one-version-per-shared-review) and orientation separately.
