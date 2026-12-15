# Project layout and paths

Use one root per production. This guide applies to scene creation, imports, previews, renders, compositing and handoff. A discussion or a request to improve cgPilot leaves production folders untouched.

## Before the first write

1. Identify the project root and the active master. Resolve real paths, check for unsaved work and inspect any existing project instructions, shot IDs, linked assets and output conventions. Confirm a location only if the choice risks changing someone else's work.
2. **Existing project.** Keep its names, directory structure, review history, application and links. Map the roles below to existing paths. Do not initialize a second tree or move files to make them match this guide. A requested migration needs a dependency inventory, a recovery point, relinking and verification before retiring originals.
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
  Scenes/
    BlueHour.<native-extension>
  Assets/
    Models/bicycle/...
    Textures/paving/...
  Previews/
    v003/
      Stills/SH010_v003_B_f0048.png
      Shots/SH010_v003_B.mp4
```

The scene, asset subfolders and numbered batch above illustrate a working project. The initializer creates no fake scene, sample media or empty version. Use the native extension and a stable, meaningful basename. Keep existing identifiers. Use short portable new names, consistent case and zero-padded shot, version and frame numbers.

| Location | Use it when |
| --- | --- |
| `Scenes/` | Save the native working scene here. For a comp-only job, keep the primary composition here. One master can contain multiple shots. Split by shot only when the production requires it. |
| `Assets/` | Preserve accepted bundles with their sidecars, source manifests and rights. Add `Models`, `Textures`, `Materials`, `HDRIs`, `Rigs`, `Plates` or `Audio` as used. Keep each bundle's internal paths intact. |
| `Previews/` | Publish completed reviews as [one version with matching variants](review.md). Never point a scene dependency at a preview. |
| `References/` | Keep supplied visual references separate from production plates. Link an approved source when no copy is needed. |
| `Cache/SH010/<effect>/` | Store rebuildable simulation or proxy data. Record the frame range and rebuild method. Preserve required baked data until a replacement is verified. |
| `Renders/SH010/<pass>/` | Write authorized image sequences and passes. Isolate reruns that could overwrite an approved sequence. |
| `Comp/`, `Exports/` | Keep downstream compositions and interchange files separate from the native master. Document units, axis and color conversions. |
| `Delivery/v003/` | Assemble only requested final files and necessary credits. Record the approved source version. Do not include private records, working caches or unrelated media. |
| `Scripts/` | Keep project-specific reproducible tooling here. Leave the cgPilot installation outside the project. |

## Resolve paths deliberately

- Write paths in `PROJECT.md` relative to the project root, for example `Assets/Textures/paving/Rough.jpg`. For a file in `Scenes/`, the corresponding filesystem link is `../Assets/Textures/paving/Rough.jpg`. Apply the host's own path notation. In a saved Blender file use `//../Assets/Textures/paving/Rough.jpg`.
- For a project-local import, direct the approved asset acquisition to the appropriate section using `--out`. Keep the library original intact. For a shared dependency, record a stable library ID and how to resolve it. Do not copy restricted packages or silently turn a library path into a missing local link.
- Preserve sequence numbering, UDIM tokens, linked libraries, proxies, case and relative sidecars. Keep persistent links out of temporary folders, download locations and personal desktop paths. Resolve each path against its actual owner. A nested model may resolve textures relative to itself.
- Before a handoff, check paths from the saved master. Verify representative frames, cache availability and required channels. For a portable delivery, reopen or resolve from a different root without the original library when permitted. Report any dependency that still requires external access.

## Python helpers

With the skill's `scripts/` directory on the import path, use `Project(master_path)` for a file directly inside a managed `Scenes/` folder. For nested shots or a custom layout, pass `Project(master_path, root=project_root)` when the review folder is `Previews/` at that root. In an unmarked legacy project, previews default to the master's directory. Preserve other established destinations using the host's workflow.

`project.relative("Assets/Textures/paving/Rough.jpg")` checks that the target exists inside the project and returns a scene-relative filesystem path. It does not update the application. Resolve the saved link after assignment. `project.review()` works with saved native files. Only [the Blender adapter](blender.md) uses `project.save()`.
