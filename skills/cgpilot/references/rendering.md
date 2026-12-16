# Render quality across a production

Apply this workflow to **every 3D application, render engine and shot**, including offline, real-time and hybrid work. Keep one quality target for the project. Give each renderer, version and device combination its own tested settings for reaching it. A shot inherits the matching setup. Record exceptions by shot ID.

## Establish the target once

1. Read the brief, existing delivery spec, approved frames and available hardware. Use the existing studio profile when present. Otherwise start with **Balanced** for production. Aim for clean detail at delivery size, stable motion and bounded work on the available machine. Keep review and final settings separate.
2. Record resolution, pixel aspect, frame rate, color pipeline, alpha, blur policy and required [compositing passes](layout.md#render-and-compositing-handoff) in the project record. These are delivery decisions. A quality adjustment must leave them, the cut, camera, lights, output paths and existing media intact.
3. Set a practical frame-time and peak memory budget from the user's limits and evidence. Include geometry, textures, acceleration structures, framebuffer, AOVs, denoiser and caches. On limited hardware run one job at a time, keep headroom for the OS and compositor and start with existing evidence. Treat unknown limits as unmeasured.
4. Save the active renderer, version, backend, device, sampling mode and stop conditions, tile or bucket policy, reconstruction or denoising, applicable temporal settings and the reference frame in [PROJECT.md](../assets/PROJECT.md) or the studio's existing register. Reuse an existing native preset when available. Keep a single source of truth.
5. For a different engine or major device change, calibrate against the same approved result. Equal sample counts, thresholds or tile sizes across renderers do not establish equal quality.

## Choose a native method

| Situation | Starting approach | Verify |
| --- | --- | --- |
| Offline path tracer with adaptive sampling | Use a modest sampling floor, a noise target and a finite ceiling. Inspect where the ceiling is reached. | Fine texture, specular highlights, shadow noise, alpha edges and denoiser stability. |
| Bucket or tiled rendering | Start with the engine's supported production mode. Reduce the region size when frame buffers or pass memory are limiting. Keep a faster verified size if memory permits. | Peak RAM/VRAM, disk cache, render time and contiguous borders. Geometry and texture residency can still dominate memory. |
| Progressive rendering | Use whole-frame refinement with an explicit stopping criterion. Keep a time limit as a safety budget when needed. | Check whether time, noise or samples ended the frame. A time cap can produce uneven noise across a cut. |
| Real-time, raster or hybrid | Use native quality tiers, screen percentage, reconstruction, spatial or temporal accumulation, shadow and reflection budgets. Allow history and simulations to settle. | First frame after a cut, disocclusion, ghosting, thin edges and motion. Check history-sensitive effects before high-resolution tiling. |

Scheduling, sampling and reconstruction are separate decisions. A renderer may combine them or expose no manual tile control. Avoid inventing an equivalent knob. Lower geometry or texture costs only when the shot can tolerate it. Preserve an approved surface, lens or lighting choice.

## Native examples

These are starting points for mapping a profile. Check the installed version, backend and host integration. Use the same procedure with unlisted renderers.

| Renderer | Native decisions to record |
| --- | --- |
| [Cycles](blender.md#cycles-quality-profile) | Adaptive minimum, noise target, maximum samples, tile size, persistent data and denoiser. The optional helper targets this engine only. |
| [Arnold](https://help.autodesk.com/cloudhelp/ENU/AR-Core/files/ac-render-settings/ac-sampling/arnold_user_guide_ac_render_settings_ac_adaptive_sampling_html.html) | Camera AA, adaptive maximum and threshold. Identify noisy components before raising global AA. |
| [Redshift](https://help.maxon.net/c4d/en-us/Content/html/VPRSRENDERER-REDSHIFT_RENDERER_TAB_SAMPLING.html) | Final render mode, unified sampling settings and threshold. Confirm required features in the chosen mode. |
| [V-Ray](https://docs-chaos.atlassian.net/wiki/spaces/VMAX/pages/113575471) | Active CPU or GPU backend, bucket or progressive sampler, noise and sampling limits. Check the time limit separately. |
| [Karma](https://www.sidefx.com/docs/houdini/solaris/kug/sampling.html) | CPU or XPU, pixel samples and the available convergence controls. Validate the settings actually used by the render delegate. |
| [Unreal Movie Render Queue](https://dev.epicgames.com/documentation/unreal-engine/cinematic-rendering-image-quality-settings-in-unreal-engine?lang=en-US) | Anti-aliasing method, spatial and temporal sample counts, warm-up, shutter and history. Validate a cut in motion. |

## Check each shot

- On creation and before queueing, read the effective values from the actual render context. Include layer and camera overrides, job presets, command-line flags and farm overrides. Report missing values. Use the native API or UI when accessible and identify checks that remain manual.
- Compare only the controls owned by the profile. Apply differences only to authorized editable work, read them back and recheck the protected settings. For locked, unknown or organization-only work, report differences without editing or rendering. Never replace a locked render or point a new job at an existing sequence.
- Use approved frames first. If authorized and needed, check one difficult region at delivery pixel density and one representative full frame for memory. For temporal defects inspect a short sequence around movement or a cut. A crop alone cannot establish full-frame memory or temporal stability. Avoid a test render after every small edit.
- Check texture retention, clean transitions, noise, flicker, edge coverage, pass integrity and the same viewing transform across cuts. Record evidence, elapsed time, peak memory when measured and any shot exception. Fix the specific bottleneck. Retain the common baseline for unaffected shots.

## Optional read-only comparison

The [comparison helper](../scripts/render_profile.py) accepts two flat dictionaries from any host or render manager. Use the same exact renderer, version and backend label in both. Include only approved quality controls in the baseline. Use real values read from the shot. Each difference is reported as `(current, target)`. A missing value is unknown and requires inspection.

```python
from render_profile import compare

# Illustrative host export. Replace these labels with the host's actual controls.
baseline = {"renderer": "Example 1 CPU", "adaptive": True, "sample_limit": 48}
actual = {"renderer": "Example 1 CPU", "adaptive": True, "sample_limit": 24}
print(compare(baseline, actual))  # {'sample_limit': (24, 48)}
```

The comparison never opens or changes a scene. An empty result covers the supplied controls only. It cannot certify image quality, hardware safety or artist approval.
