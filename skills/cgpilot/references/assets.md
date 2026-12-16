# Ready-made PBR materials and models

## Choose by shot requirements

Source only what the assignment needs. During a workflow discussion or creative conversation, leave the commands below idle. For “show me alternatives”, compare listings and terms. Acquire files for authorized integration or on direct request. Avoid speculative collections and model presets.

1. **Describe the surface and geometry separately.** For worn oak, identify board width, joints, grain, polish and grazing response. For a chair, identify arm profile, seat depth, seams, the back, the underside and upholstery curves. Start both searches before detailing.
2. **Set the substitution boundary.** Preserve an approved product or recognizable identity when required. For substitutes, preserve class, era, proportions, the visible side and action. Check permitted user assets and local public caches first. Search original sources by exact designation, then category and defining features. Check thumbnails and specifications before downloading.
3. **Search Fab first for new models.** Use the [source order](#source-order) below. Verify the listing, creator, current price, license, download availability and compatible files. Respect the artist's source restrictions, access controls and budget.
4. **Compare viable options.** Prioritize silhouette and scale, required maps and visible details, separable moving parts, adaptation time and memory. Highlight continuity matters more than a raw polygon count on a polished close-up. Return one winner and one fallback if useful. Stop when the candidate meets the shot requirements.
5. **Adapt before rebuilding.** Try a similar model, material replacement or donor parts. Model the missing geometry only if a suitable base is unavailable and the user allows it. State the reason. If manual replacement is forbidden, preserve the original or label a temporary proxy and explain what remains unresolved.

## Source order

- **Existing work.** Reuse a suitable approved asset before searching online. Preserve any explicit source or licensing requirement.
- **Fab first.** Start an external model search with [Fab, Price set to Free](https://www.fab.com/search?is_free=1). Select 3D and compatible formats. For scanned objects, vegetation and surfaces, start with [free Quixel Megascans](https://www.fab.com/sellers/Quixel%20Megascans?is_free=1). For manufactured or rigged assets search across Fab publishers. Check [the actual product page](https://dev.epicgames.com/documentation/fab/purchasing-and-downloading-assets-in-fab) for price at the applicable tier and [source files versus reference-only access](https://www.fab.com/eula). A free badge alone does not establish suitability for a particular application or redistribution.
- **Other sources.** When a free Fab listing falls short or access is unavailable, try [Poly Haven](https://polyhaven.com/) for models, PBR and HDR environments, [ambientCG](https://ambientcg.com/) for scanned surfaces, [Blend Swap](https://www.blendswap.com/) or [Sketchfab](https://sketchfab.com/) for specific shapes. Prefer a suitable free equivalent over imposing a new cost. If the budget allows a paid suggestion, explain what it improves and quote the current price. Never purchase without authorization.

Use Fab's public catalog for discovery. The local helper below searches local files and Poly Haven. A helper result cannot establish availability on Fab.

## Local commands

Run the examples from the folder containing the active `SKILL.md`. You can also set `A` to the absolute path of that copy of `scripts/assets.py`. Use the system Python 3 interpreter. It does not open a scene application. Network access is opt-in. The query requires all terms. Remove secondary qualifiers or try synonyms after an empty result. Search for the underlying material separately from a weather layer.

```sh
A="./scripts/assets.py"
python3 "$A" find "wood" --kind texture
python3 "$A" find "hanging lamp"
python3 "$A" probe "/path/model.glb"
python3 "$A" find "chair" --folder-only "/path/approved-models"
python3 "$A" check "/path/approved-models/rough_wood-1k"
python3 "$A" find "overcast" --kind hdri --online
python3 "$A" get rough_wood --kind texture --online
python3 "$A" get hanging_industrial_lamp --online
```

- **find** searches prepared bundles, optional local caches and available Poly Haven indexes. Use `--folder DIR` to include an approved asset folder. Use `--folder-only DIR` to isolate one folder, exclude other sources and group prepared sets. Avoid scanning the entire home folder. With permission, `--online` gets the live [Poly Haven index](https://polyhaven.com/our-api) for one category. Matching runs locally. A missing cache is normal on a fresh machine.
- **check DIR** validates a previously prepared bundle's SHA-256 digests, files and dependencies without writes. A local manifest can reveal corruption. Confirm authorship and license independently.
- **get ID** accepts one case-sensitive Poly Haven identifier. Choose model (default), texture or hdri. For a project-specific bundle, pass `--out DIR` with the appropriate [asset folder](layout.md). Otherwise the shared library defaults to `~/Documents/Codex/cgPilot/Library`. Existing installations keep using their old library when present. Preserve the library original. The bundle's `source.json` includes the source, authors when available, hashes and transfer size. Verify credits on the source page. Do not pass IDs from other libraries.
- Start at 1k with a 64 MiB total bundle budget. For a foreground object, consider `--size 2k`, `--size 4k`, `--prefer-png` for texture maps and `--max-mib`. Choose the channel that limits the shot. See [selective map upgrades](#selective-map-upgrades). Cached files are checked against the publisher's length and MD5. Add `--online` for permitted missing files. An interrupted download retains verified components in a hidden .partial- folder alongside the target. A retry at that location reuses those parts. For repeated timeouts, check the cache and transfer limit, then try a smaller set or another approved source. Incomplete bundles are withheld. If the required variant is missing, check another format or source. Diffuse alone does not establish PBR coverage.
- **probe FILE** reads GLB and glTF 2.0 metadata. It estimates mesh triangles before instancing, UV0 coverage, normals, external files, skins and animations. Exit code 2 reports absent or short dependencies. Inspect embedded data and actual geometry after import. Unsafe paths and external URLs are rejected. Inspect other formats with the appropriate native tools. Filename matches alone do not prove compatibility. Keep script execution disabled when examining unfamiliar files.
- Override the shared library with `CGPILOT_ASSET_POOL`. Point `CGPILOT_ASSET_CACHE` at an existing compatible index of maps, library files and props. The older `BLENDER_ASSET_POOL` and `BLENDER_ASSET_CACHE` variables remain fallbacks. Only reuse assets across projects when authorized.

## Import and validate

Preserve the source. On a test import into an isolated group or layer, check units, up axis, negative scale, overlapping faces, shading, UVs, map orientation, origins, separable parts, texture paths and decoders. Inspect rear and close views. Check intended two-sided surfaces before removing coincident geometry. Test joint axes and actual rotation before rigging.

Color maps usually use sRGB. Treat roughness, metallic, height, AO, normals and masks as non-color data. Check the tangent basis and normal convention expected by the target shader. Convert the green channel only when the conventions differ. Distinguish gloss from roughness. Verify ORM or ARM channel assignments against the source. Painted metal exposes its metallic substrate at chips. Avoid applying AO twice. Test physical scale and texture movement. Cloth prints should deform with the fabric. Use real relief where contact or silhouette changes.

Compare the imported object with the surroundings for scale, aging, wetness, sharpness, grain and highlight response. Preserve attribution and modifications in the handoff. Record the reason for rejecting a costly candidate when that prevents another failed attempt.

## Selective map upgrades

At the closest approved view, identify what breaks down. For a smeared highlight inspect roughness and normals. For blurred markings inspect colour or mask detail. Check actual pixel dimensions on the connected inputs, mapping scale and filtering before increasing resolution.

Trace shared materials and masks. Keep a local override when only one surface needs more detail. Where a feature crosses a material boundary, preserve its alignment on both sides. Compare a recognizable feature at the same scale before and after the swap. If a changed channel also drives displacement, collisions or effect placement, recheck those dependencies.
