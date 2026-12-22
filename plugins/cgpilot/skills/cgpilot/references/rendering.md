# Render quality across a production

Set one quality target for every shot. Use the studio profile or start at **Balanced**. Match an approved frame and the hardest motion or surface at delivery size. Record time and peak memory budgets, hardware, evidence and exceptions. Calibrate per engine, version and device.

## Native controls

- **Offline** — Set a sampling floor, noise target and ceiling. Inspect where sampling stops, retained detail, highlights, alpha and denoising. [Cycles example](blender.md#cycles-quality-profile).
- **Tiles or buckets** — Use supported scheduling. Reduce region size for framebuffer pressure. Check seams, memory and throughput. Tiles cannot bound scene residency.
- **Progressive** — Specify a stopping criterion. A time cap can cause inconsistent noise.
- **Real-time or hybrid** — Check resolution, reconstruction, history, warm-up, shadows, reflections, ghosting and disocclusion around cuts.

On limited hardware use one job, instance repeated geometry, reduce distant detail first and monitor memory. CPU limits do not cap VRAM. A crop tests detail. Full-frame memory and temporal stability need separate evidence.

## Passes

Before queueing, [test](craft.md#compositing-and-editing) the [comp handoff](layout.md#render-and-compositing-handoff) from render through export. Start with beauty. Add only needed controls.

Write one multilayer OpenEXR per frame with lossless ZIP compression. Store light and color as 16-bit float (HALF). Keep depth, position, motion vectors and Cryptomatte at the renderer's native precision. Blender writes them as 32-bit float even when the file is set to half. Keep color scene-linear, data ungraded, native channel names and metadata intact.

- Selection — Use Cryptomatte in 32-bit float when the comp host reads it. Otherwise use named object or material mattes or stable unique colors. Test edges, transparency and persistence. Omit light groups by default.
- Post blur — Sharp beauty, vectors and depth. Check units, direction, moving camera, occlusions and shutter. Avoid double blur.
- Add depth for depth effects and emission for glow as needed.

Run [preflight.channels](../scripts/preflight.py) on measured header types and planned names. Check expected frame paths with `missing_files` before decoding. Check range and precision in comp, especially distant depth and fast motion. Resolve overflow, banding or an unreadable channel before queueing. Verify alpha, dimensions, aspect, numbering, FPS and handles.

## Color

Agree the delivery color space, then fix the view transform, look and exposure before judging light. Record them in the [project record](../assets/PROJECT.md#sequence-and-working-paths). Scene-linear EXR leaves the view transform out, so apply the recorded one once in comp and match it to the approved beauty on the test frame. Tag the delivery with its primaries, transfer, matrix and range.

## Check each shot

Read effective layer, camera, job and farm overrides before production. Compare only quality controls. [render_profile.compare](../scripts/render_profile.py) accepts baseline and actual flat dictionaries with identical renderer labels. Missing values stay unknown.

Audit locked, uncertain or organization-only work without writes. Apply only authorized differences and read back. Preserve cameras, light, cut, passes, blur, color and paths. Check storage and overwrite risks. Verify cross-cut noise, detail and playback before accepting a change.
