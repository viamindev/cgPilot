# Project layout and paths

Before writing, confirm the real root, active master, unsaved work and locks. Keep inherited paths and conventions. For migrations check collisions and recovery first. A move-only request preserves file contents and settings. Map old to new paths and report broken links or stale outputs.

Before downloads, generation or snapshots, run [project.py](../scripts/project.py) from the skill folder. A name selects `~/developer/<name>` on every platform. Use the printed absolute root for subsequent commands and app output. Honor explicit locations outside the chat, skill and other repositories. Resume existing projects in place by real path. Keep the [record](../assets/PROJECT.md) marker.

```sh
ROOT=$(python3 scripts/project.py init "My Project" --include Cache Assets/Textures)
python3 scripts/project.py shot "$ROOT" SH010 SH020 --include Renders Comp
```

## Local storage

Confirm [ignore rules](../assets/project-ignore.txt) before writing media. Use project output folders for renders, sequences, reviews and exports. Keep stage captures beside their decisions in `Stages/`. Use ignored `Cache/`, `Build/` or system temporary storage for simulations, scratch scenes, duplicate assets, audio intermediates, environments and builds. Never stage production in the chat or skill.

Track lightweight sources, settings, decisions and relative manifests. Version binaries by explicit choice. Preserve approved scenes, originals, references and required caches even when ignored. Verify with `git check-ignore -v`, `git status` and `git ls-files`. Ignore rules cannot untrack files or guarantee snapshot exclusions. Compare `project.py audit "$ROOT"` reports for tracked outputs and Git object growth. Report concerns without deleting work, snapshots or history.

## Multiple shots

Share scenes across related angles. Separate independent, locked or heavy shots. Register masters in place. Keep portable IDs (`SH010`, `SQ020_SH010`) stable through reorders. Reserve `Edit` and version numbers. Track source, camera or comp, range, approval and latest review per ID.

| Path | Use |
| --- | --- |
| `Scenes/<ID>/` | One native master per editable shot. Use `Scenes/` for a shared master. Save in place with one rotating recovery copy where supported. |
| `Assets/` | Shared originals, [credits](rights.md) and dependencies. Pin revisions used by locked shots. Keep references separate from plates. |
| `Previews/v###/` | `review(scope="shared")` for the whole cut. |
| `Previews/<ID>/v###/` | `review(scope="shots")` for [registered shots](review.md#one-version-per-shared-review). Both use Stills and Shots. |
| `Cache/<ID>/` | Simulation data by effect. Mark required caches. Record range, inputs and rebuild method. |
| `Audio/<ID>/` | [SoundCraft](craft.md#soundcraft) session and linked media. Put mix WAVs in `Assets/Audio/<ID>/`. Substitute `Edits` for shared cuts. Add these folders manually as needed. |
| `Delivery/v###/` | Agreed finals, permitted sources and credits. |
| `Stages/` | [Stage gates](gates.md): `state.json` and one folder per stage and round with evidence, reviews and the Gatekeeper audit. Created by `stage.py init`. |

## Render and compositing handoff

Under `Renders/<ID>/` use `Passes/v###/` for one multilayer EXR per frame (`<ID>_v###_####.exr`). Add `Beauty/v###/` under the same version only if required. Test the [destination importer](rendering.md#passes) first.

For new [EffectCraft projects](craft.md#effectcraft), put the shared master in `Comp/`, for example `Comp/MASTER_COMP.ecproj`. Keep existing masters and per-shot projects in place.

Under `Comp/<ID>/` keep interchange files and shot projects from other hosts in `Projects/`, extra inputs in `Media/`, rendered intermediates in `Precomps/` and exports in `Output/v###/`. Use `Comp/Edit/` for shared edit exports. Link render sources in place. Version renders, compositions and reviews independently.

## Resolve paths

Record root-relative paths. Resolve links from their owner. Preserve case, UDIMs, frame padding, libraries and sidecars. Keep temporary files out. Test relocation before portable delivery. Flag external dependencies.

With `scripts/` on the Python path use `Project(master_path, root=project_root)` from `project`. `project.relative(path)` checks an existing target and returns a master-relative path. Assign it using host syntax. Only [Blender](blender.md) uses `project.save()`.
