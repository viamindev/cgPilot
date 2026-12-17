# Project layout and paths

Before writing, confirm the real root, active master, unsaved work and locks. Keep inherited paths and conventions. For migrations check collisions and recovery first. A move-only request preserves file contents and settings. Map old to new paths and report broken links or stale outputs.

For new work use one root outside the skill, library and journal. Run [project.py](../scripts/project.py) from the skill folder. Add only needed sections. Keep the layout marker in the local [project record](../assets/PROJECT.md). Reruns preserve existing work.

```sh
python3 scripts/project.py init "$ROOT" --include Assets/Textures
python3 scripts/project.py shot "$ROOT" SH010 SH020 --include Renders Comp
python3 scripts/project.py shot "$ROOT" SH020 --include Cache Scripts
```

## Multiple shots

Share one scene for related angles. Separate independent, locked or heavy shots. Register existing masters in place. Keep IDs stable through reorders. Use portable IDs such as `SH010` or `SQ020_SH010`. Reserve `Edit` and version numbers. Map ID to source, camera or comp, frame range, approval and latest review.

| Path | Use |
| --- | --- |
| `Scenes/<ID>/` | One native master per editable shot. Use `Scenes/` for a shared master. Save in place with one rotating recovery copy where supported. |
| `Assets/` | Shared originals, [credits](rights.md) and dependencies. Pin revisions used by locked shots. Keep references separate from plates. |
| `Previews/<ID>/v###/` | [Review batch](review.md#one-version-per-shared-review) with Stills and Shots. Omit ID for a shared master. |
| `Cache/<ID>/` | Rebuildable data by effect. Record range, inputs and rebuild method. |
| `Audio/<ID>/` | [SoundCraft](craft.md#soundcraft) session and linked media. Put mix WAVs in `Assets/Audio/<ID>/`. Substitute `Edits` for shared cuts. Add these folders manually as needed. |
| `Delivery/v###/` | Agreed finals, permitted sources and credits. |

## Render and compositing handoff

Under `Renders/<ID>/` use `Passes/v###/` for multilayer EXRs or aligned split channels. Add `Beauty/v###/` under the same version only if required. Test the [destination importer](rendering.md#passes) first.

Under `Comp/<ID>/` keep native work or project exports in `Projects/`, extra inputs in `Media/`, materialized intermediates in `Precomps/` and masters in `Output/v###/`. Use `Comp/Edit/` for a shared timeline. Link render sources in place. Version renders, comps and reviews independently.

## Resolve paths

Record root-relative paths. Resolve links from their owner. Preserve case, UDIMs, frame padding, libraries and sidecars. Keep temporary files out. Test relocation before portable delivery. Flag external dependencies.

With `scripts/` on the Python path use `Project(master_path, root=project_root)` from `project`. `project.relative(path)` checks an existing target and returns a master-relative path. Assign it using host syntax. Only [Blender](blender.md) uses `project.save()`.
