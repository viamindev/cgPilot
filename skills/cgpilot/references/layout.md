# Project layout and paths

Use one root per production. This guide applies to scene creation, imports, previews, renders, compositing and handoff. A discussion or a request to improve cgPilot leaves production folders untouched.

## Before the first write

1. Identify the project root and the active master. Resolve real paths, check for unsaved work and inspect any existing project instructions, shot IDs, linked assets and output conventions. Confirm a location only if the choice risks changing someone else's work.
2. **Existing project.** Keep its names, directory structure, review history, application and links. Map the roles below to existing paths. Do not initialize a second tree or move files to make them match this guide. For a requested migration, inventory dependencies, preserve a recovery route, check for collisions and verify the resulting files. When the artist requests a move only, keep native files byte-identical, map old paths to new ones and flag unresolved links and stale render destinations. Relink only within scope.
3. **New project.** After production or project setup is authorized, run the initializer from the folder containing the active `SKILL.md`. Supply the chosen project path outside the skill, asset library and journal. Create the three core directories immediately. Fill in [PROJECT.md](../assets/PROJECT.md) with the brief, working paths, sources, decisions and last review. Keep its layout marker. This one local file replaces separate running logs.
4. When command execution is unavailable, create the same layout through the host's file tools if permitted. Keep existing studio conventions and record any difference. Never claim to have created or verified files without evidence.

```sh
python3 scripts/project.py init "/work/BlueHour"
python3 scripts/project.py init "/work/BlueHour" --include References Assets/Models Assets/Textures
```

The second call is an example of adding only the sections now needed. Repeating an initialization preserves the master and project record. An unfamiliar populated root requires inspection.

## Where each file belongs

```text
BlueHour/
  PROJECT.md
  Scenes/SH010/BlueHour.<native-extension>
  Assets/
    Models/bicycle/...
    Textures/paving/...
  Previews/SH010/v003/
    Stills/SH010_v003_B_f0048.png
    Shots/SH010_v003_B.mp4
  Renders/SH010/
    Beauty/
    Passes/v002/SH010_v002_0048.exr
  Comp/SH010/
    Projects/
    Media/
    Precomps/
    Output/
```

For independent shots, put the department first and the stable shot ID second. The example shows one shot of a larger project. Repeat the same structure for the other shots. The initializer creates no fake scene, sample media or empty version. Use the native extension and a stable, meaningful basename. Keep existing identifiers. Use short portable new names, consistent case and zero-padded shot, version and frame numbers.

| Location | Use it when |
| --- | --- |
| `Scenes/` | Keep each independent master in its shot folder. A shared master may live at the section root. A comp-only job can use its native comp project as its master. |
| `Assets/` | Preserve accepted bundles with their sidecars, source manifests and rights. Add `Models`, `Textures`, `Materials`, `HDRIs`, `Rigs`, `Plates` or `Audio` as used. Keep each bundle's internal paths intact. |
| `Previews/` | Publish completed reviews as [one version with matching variants](review.md). Never point a scene dependency at a preview. |
| `References/` | Keep supplied visual references separate from production plates. Link an approved source when no copy is needed. |
| `Cache/SH010/<effect>/` | Store rebuildable simulation or proxy data. Record the frame range and rebuild method. Preserve required baked data until a replacement is verified. |
| `Renders/SH010/` | Store the separate beauty and source passes for compositing. Keep previously rendered versions intact. |
| `Comp/SH010/`, `Exports/SH010/` | Separate working comps and outputs from interchange files. Document units, axes and color conversions. |
| `Delivery/v003/` | Assemble only requested final files and necessary credits. Record the approved source version. Do not include private records, working caches or unrelated media. |
| `Scripts/` | Keep project-specific reproducible tooling here. Leave the cgPilot installation outside the project. |

## Multiple shots

Use the [sequence plan](sequence.md) to identify the work. Keep one project root and one shot register in `PROJECT.md`, or link the studio's existing register. Map each stable ID to its native file, scene or composition, source range, camera, status and latest approved review. Keep edit order in the register. A new opening shot can have a later ID than the ending.

Keep related angles together when they share action in one editable scene. Use separate masters for independently edited, locked or memory-heavy shots. If an existing film is approved, register its current path and protect it. A new shot can sit beside it without moving files, renaming media or changing the approved timeline.

For independent shots use the following command from the installed skill directory. It accepts a new root or a cgPilot project with its original layout marker. It creates the common layout, `Scenes/<ID>/` and `Previews/<ID>/`. Include `Renders Comp` for every shot intended for a compositing handoff. Request other sections as needed.

```sh
python3 scripts/project.py shot "/work/BlueHour" SH010 SH020 --include Renders Comp
python3 scripts/project.py shot "/work/BlueHour" SH020 --include Cache Scripts References
```

| Scope | Example | Rule |
| --- | --- | --- |
| Project | `Assets/Models/bicycle/`, `Assets/Textures/`, `References/` | Share approved originals, materials and credits. Record the asset revision used by locked shots before changing a shared source. |
| Shot | `Scenes/SH020/Window.<native-extension>` | Save in place. Keep each local camera, lighting change and motion override with its shot. |
| Shot data | `Cache/SH020/cloth/`, `Renders/SH020/Passes/v002/`, `Comp/SH020/Projects/` | Keep rebuildable data, outputs and local scripts isolated. The optional sections also include `Exports` and `Scripts`. |
| Review | `Previews/SH020/v003/Shots/SH020_v003.mp4` | Share one release number across all shots and cut variants reviewed together. |
| Edit | `Comp/Edit/`, `Delivery/v003/` | Keep the assembled edit and its delivery at project scope. Record the source versions in the cut. |

Use short IDs beginning with a letter or digit and containing ASCII letters, digits, hyphens or underscores. Reserve `Edit` for the shared edit and `v` followed by digits for release folders. For projects with multiple sequences qualify new IDs, for example `SQ020_SH010`. Keep existing studio identifiers when using a custom layout. A rerun adds missing folders and preserves decisions. The command creates no native files, shot entries or media.

## Render and compositing handoff

The render is the source. Keep comp output downstream. Import source frames by reference so one rerender can feed several comp versions. Use the same render version for all channels produced together, and a fresh version when a rerun could overwrite a prior result. Number comp outputs separately and record their exact render inputs. A review number identifies a review only.

| Path under the project root | Contents |
| --- | --- |
| `Renders/<ID>/Beauty/v###/` | Standalone image sequence when required. Skip a duplicate beauty if Combined in a multilayer file is sufficient. |
| `Renders/<ID>/Passes/v###/` | One multilayer EXR per frame including the beauty, or one subfolder per split pass. Keep frame padding, range, data window and resolution aligned. |
| `Comp/<ID>/Projects/` | One active native project or supported project export. Keep necessary autosaves alongside it. Create no placeholder projects for possible hosts. |
| `Comp/<ID>/Media/` | Extra plates, overlays or elements unique to the comp. Share common sources under `Assets/`. |
| `Comp/<ID>/Precomps/<element>/v###/` | Materialized intermediate sequences needed by another step. Keep internal precompositions in their native project. |
| `Comp/<ID>/Output/v###/` | Versioned composited master or sequence. Send review encodes to `Previews/<ID>/` and agreed deliverables to `Delivery/`. |
| `Cache/<ID>/Comp/` | Disposable host caches, created only when needed. Never treat them as handoff media. |

Choose the actual host before committing a sequence. Store an [After Effects project](https://helpx.adobe.com/after-effects/desktop/work-with-projects/after-effects-projects/projects.html) (`.aep`), a [Nuke script](https://learn.foundry.com/nuke/15.1v5/content/timeline_environment/conforming/saving_loading.html) (`.nk`) or the equivalent native file in `Projects/`. For [DaVinci Resolve](https://documents.blackmagicdesign.com/UserManuals/DaVinciResolveEditorsGuide.pdf#page=29), record the live project library and project name locally. Store a portable `.drp` export here when needed and retain the referenced media separately. If one host project contains the entire edit, use `Comp/Edit/Projects/` once and map each shot to its comp or timeline in the register.

Before an authorized render, agree on the minimum useful channels and test the actual importer. Start with beauty. Add masks or named IDs for selections, depth for depth work, motion vectors for post blur, or light groups for requested relighting. Confirm channel names, precision, color spaces, alpha convention, ID selection, vector direction and scale on representative frames. Keep data passes free of display transforms and creative grading. Avoid baking the same blur twice. Check handles, missing files, free space and overwrite settings. Leave untested assumptions in the handoff.

## Resolve paths deliberately

- Write paths in `PROJECT.md` relative to the project root, for example `Assets/Textures/paving/Rough.jpg`. For a file in `Scenes/`, the corresponding filesystem link is `../Assets/Textures/paving/Rough.jpg`. Apply the host's own path notation. In a saved Blender file use `//../Assets/Textures/paving/Rough.jpg`.
- For a project-local import, direct the approved asset acquisition to the appropriate section using `--out`. Keep the library original intact. For a shared dependency, record a stable library ID and how to resolve it. Do not copy restricted packages or silently turn a library path into a missing local link.
- Preserve sequence numbering, UDIM tokens, linked libraries, proxies, case and relative sidecars. Keep persistent links out of temporary folders, download locations and personal desktop paths. Resolve each path against its actual owner. A nested model may resolve textures relative to itself.
- Before a handoff, check paths from the saved master. Verify representative frames, cache availability and required channels. For a portable delivery, reopen or resolve from a different root without the original library when permitted. Report any dependency that still requires external access.

## Python helpers

With the skill's `scripts/` directory on the import path, `Project(master_path)` recognizes a native file in managed `Scenes/` or `Scenes/<ID>/`. A link from `Scenes/SH020/` back to shared textures starts with `../../Assets/Textures/`. For a deeper or custom layout pass `Project(master_path, root=project_root)` when the review folder is `Previews/` at that root. In an unmarked legacy project, previews default to the master's directory. Preserve other established destinations using the host's workflow.

`project.relative("Assets/Textures/paving/Rough.jpg")` checks that the target exists inside the project and returns a scene-relative filesystem path. It does not update the application. Resolve the saved link after assignment. `project.review()` works with saved native files. Only [the Blender adapter](blender.md) uses `project.save()`.
