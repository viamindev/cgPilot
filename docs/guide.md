# cgPilot production guide

[README](../README.md) · [Install](install.md) · [Stages](stages.md) · [Projects](#new-projects) · [Privacy](#memory-and-privacy) · [Assets](#assets) · [Licenses](#tools-and-licenses) · [Contribute](../CONTRIBUTING.md)

## New projects

Run from the checkout. A bare name creates a separate project under your home directory in `developer/`. Supply an absolute path for another location or an existing project. Use `./Name` for an explicit relative path. The helper leaves Git initialization to you.

```sh
python3 skills/cgpilot/scripts/project.py init MyProject
```

```text
~/developer/MyProject/
  .gitignore
  PROJECT.md
  Scenes/
  Assets/
  Previews/
```

The [storage rules](../skills/cgpilot/references/layout.md#local-storage) precede media creation. Existing ignore rules stay last so local overrides apply. In a Git project run `python3 skills/cgpilot/scripts/project.py audit MyProject` to see object storage, tracked exclusions and the largest indexed files. Compare reports over time. The audit never cleans files or history.

[PROJECT.md](../skills/cgpilot/assets/PROJECT.md) holds working paths, decisions and handoff notes. The [layout guide](../skills/cgpilot/references/layout.md) covers relative links, optional folders and existing projects. Keep one native master per editable scene. Publish one number per review, including A/B variants. Initialization never opens the scene application.

For [independent shots](../skills/cgpilot/references/layout.md#multiple-shots), organize by section, then shot ID. The first command below prepares two shots for rendering and [compositing](../skills/cgpilot/references/layout.md#render-and-compositing-handoff). The second adds a cache and scripts for one shot. Assets, review numbering and the project record stay shared.

```sh
python3 skills/cgpilot/scripts/project.py shot MyProject SH010 SH020 --include Renders Comp
python3 skills/cgpilot/scripts/project.py shot MyProject SH020 --include Cache Scripts
```

| Project section | Example after production starts |
| --- | --- |
| Native work | `Scenes/SH010/Workshop.<native-extension>` |
| One review across shots | `Previews/SH010/v003/Stills/`, `Previews/SH020/v003/Shots/` |
| Render sources | `Renders/SH010/Beauty/v002/`, `Renders/SH010/Passes/v002/` |
| [EffectCraft master](../skills/cgpilot/references/craft.md#effectcraft) | `Comp/MASTER_COMP.ecproj` holds the edit, shots and composition versions. |
| Shot media and exports | `Comp/SH010/` with `Projects/`, `Media/`, `Precomps/` and `Output/` |
| Audio when needed | Sessions in `Audio/SH010/`, mixes in `Assets/Audio/SH010/`. Use `Edits/` in place of the shot ID for shared cuts. |

Setup preserves existing files and creates no versions or media. Use [`review(scope="shared")`](../skills/cgpilot/references/review.md#one-version-per-shared-review) for `Previews/v###/` or `review(scope="shots")` for `Previews/<ID>/v###/`. Unknown shot IDs stop the batch.

## Memory and privacy

The public skill collects [reusable production methods](../skills/cgpilot/references/method.md) through reviewed changes. Personal experience stays separate.

| Record | Where it lives | What moves between devices |
| --- | --- | --- |
| General techniques | This repository | Skill updates through Git |
| Preferences, personal lessons and open questions | `~/Documents/Codex/cgPilot/Experience.md` | Only this journal, if you opt in |
| Shot history and decisions | Local project notes or the working scene | Nothing through journal sync |

### Optional journal sync

The default journal path is `~/Documents/Codex/cgPilot/Experience.md` for compatibility across both clients. Use private records only in clients authorized to read them. Local by default. To share the journal across your own devices, create a dedicated **private** GitHub repository and sign in to [GitHub CLI](https://cli.github.com/) on each machine. Anyone with access to that repository can read the journal and its history. Keep project details and credentials out of it.

From the installed folder containing `SKILL.md`, replace `OWNER/REPO` with that private repository.

```sh
python3 scripts/journal.py connect OWNER/REPO
python3 scripts/journal.py pull
```

On the first device with an existing journal, review it and run `python3 scripts/journal.py push` to seed the repository. On other devices the pull retrieves the journal. Once enabled, cgPilot checks before starting or resuming a project and uploads reviewed changes at handoff. There is no background process. Conflicting edits stop sync and preserve both versions. See [conflict recovery and disconnection](../skills/cgpilot/references/handoff.md#optional-private-journal-sync).

## Assets

Prefer free assets cleared for commercial work. Reuse approved files first. For external models, start with [Fab Free](https://www.fab.com/search?is_free=1) and Quixel scans. Scout can research any permitted source, including individual artists and specialist libraries. The [command-line helper](../skills/cgpilot/scripts/assets.py) searches local files and, optionally, [Poly Haven](https://polyhaven.com/our-api). No asset packs ship with cgPilot.

Scout compares published claims with photos, diagrams or footage of the real subject. The Lead [checks the actual files](../skills/cgpilot/references/assets.md#import-and-validate), including the mesh, dependencies and active shader inputs. Judge [texture resolution](../skills/cgpilot/references/assets.md#selective-map-upgrades) by the closest view at delivery size.

Restricted assets remain useful within their permitted scope. Flag noncommercial or unclear terms in the conversation and credits. A license can allow a rendered advertisement while forbidding delivery of the underlying model. [Track both decisions](../skills/cgpilot/references/rights.md) and identify any replacement or client license needed.

## Tools and licenses

| Stage | Tool | Software license |
| --- | --- | --- |
| 3D, animation and rendering | [Blender](https://www.blender.org/) | [GNU GPL](https://www.blender.org/about/) |
| Compositing, VFX and motion graphics | [EffectCraft](https://getartcraft.dev/apps/effectcraft) | [MIT or Apache-2.0](https://github.com/storytold/effectcraft#license-and-credits) |
| Editing and continuity | [FilmCraft](https://getartcraft.dev/apps/filmcraft) | [MIT or Apache-2.0](https://github.com/storytold/filmcraft#license-and-credits) |
| Sound design and mixing | [SoundCraft](https://getartcraft.dev/apps/soundcraft) | [MIT or Apache-2.0](https://github.com/storytold/soundcraft#license-and-credits) |
| Automation, timing and signal processing | Python and optional NumPy | [PSF](https://docs.python.org/3/license.html) · [NumPy BSD](https://numpy.org/doc/stable/license.html) |
| Encoding and media checks | FFmpeg and ffprobe | [LGPL or GPL, depending on build](https://ffmpeg.org/legal.html) |

**What “free” covers.** cgPilot is [MIT licensed](../LICENSE). AI clients, models and hosted services have their own terms and may cost money. Each external asset needs its own [rights check](../skills/cgpilot/references/rights.md), including commercial use and delivery of source files.

## Focused review

For walking, [choose a tracking method](motion-research.md) and check the contact, release and recovery against footage.

From the skill folder, run `python scripts/guide.py production#weight-and-inertia team#motion-review`. Use a reference filename without its extension and the linked heading slug. Multiple sections share one introduction. Read unanchored documents directly.

For physical animation, [trace the load and momentum](../skills/cgpilot/references/motion/validation.md#motion-evidence) before refining poses. Plan Animation with `--dynamics` or use `--self-contact` for deforming meshes. The second option includes both checks. A skinned mesh in the upstream manifest triggers them automatically. Review weight transfer, inertia and surface intersections separately.

Use [preflight](../skills/cgpilot/scripts/preflight.py) with measured data from the host. For example, `weights({12: [0.3, 0.6]})` flags a vertex whose deform weights total 0.9. Pass signed distances or local angles and matching bounds to `ranges`. Use `maps` for actual and minimum dimensions, `channels` for measured EXR types and required names, and `missing_files` for expected paths. Report scope, missing data and affected IDs. Empty inputs prove nothing. Use `overlaps` on selected, nondegenerate XYZ triangle pairs in the same space. Touching counts as a candidate. The optional tolerance pads projected intervals. Check penetration separately. These samples cannot certify full meshes, decode frames or judge the shot.
