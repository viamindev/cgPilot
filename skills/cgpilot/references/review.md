# Creative reviews and file organization

For a new project, start with the [interview](interview.md). After that, ask at genuine creative forks. Existing images or a verbal comparison can be enough in a discussion. Use the file operations below only for assigned production.

## Ask at the right moment

Good moments include fixing a hero silhouette, taking on expensive surface work and choosing a lighting direction, camera move or pace. A small detail can merit a question if it changes the story. Avoid mandatory polls at every step. Respect earlier decisions.

- Show where the choice arises. Use matched frames, short clips, verified asset listings or two clear descriptions. Identify the source, camera, frame and viewing mode when relevant. Distinguish an idea from a result actually captured. Avoid making three full videos to compare one beat.
- Ask one focused question at a time. Offer two or three distinct A/B/C alternatives, describe what changes for the viewer and recommend one with a reason. Support freeform replies, combinations and keeping the current result. Keep option letters consistent across questions and previews.
- Distinguish “show me before animation” from “wait for my approval before animation”. Show the requested milestone in either case. For an explicit approval point, wait for the user before dependent work.
- For a close reference match, offer choices only where the reference leaves room. Keep A as the baseline when useful. Change one variable in B. Add C only for a distinct direction. For materials, hold lighting fixed. For timing, hold the path fixed. For camera comparisons, preserve the subject pose.
- Continue independent work within the assignment while awaiting an answer. Silence is never approval. For nonblocking choices, an explicitly stated reversible assumption can keep work moving. Accept delegated decisions and explain them briefly.
- Record approved choices and the remaining check in English in the [project record](layout.md) or an existing equivalent. During planning, keep this in the conversation. Revisit an approved choice only when asked or when evidence reveals a problem.

**Example question**

> What should catch the viewer's attention first in the watch repair shop?
>
> **A.** A glint on the watch case draws the eye straight to the mechanism.
>
> **B.** The edge of the lamp enters first. The watch appears as the camera moves closer.
>
> I'd choose B because the viewer discovers the watch with the camera.

**Example decision**

> SH010 · v003 B · frame 48. Low camera and reveal timing approved. Preserve the lamp silhouette. Refine only the polished patch on the bench.

The batch and frame identify the requested change. For a mixed choice, list the approved elements. Keep useful alternate settings as controls or named cameras in the same scene. A media review does not preserve the full historical state of a project.

## One working file

Use one stable native master under the [project layout](layout.md). Verify the open path and any external edits before saving. Keep one rotating recovery copy where supported. Preserve unsaved work and vendor originals. Use the native save operation and one writer. Separate project copies require a request. Clarify the target when several masters are plausible.

## One version per shared review

```text
Workshop/
  Scenes/
    Workshop.<native-extension>
  Previews/
    v003/
      Stills/
        SH010_v003_A_f0048.png
        SH010_v003_B_f0048.png
      Shots/
        SH010_v003_A.mp4
        SH010_v003_B.mp4
```

- Assign one increasing number per completed review, starting with v001. Never replace a published version. Drafts, scene saves and resending the same files do not consume numbers.
- Keep shot IDs stable. Match letters across stills and video. Omit the letter for a single result. Create folders only as needed. Including the version in the filename keeps media identifiable outside the folder.
- Verify content, orientation, legibility, camera and duration before release. Publish the entire batch after it passes. Link the master and the specific files shown.
- Keep disposable buffers, test imports and temporary segments in a transient workspace. Ensure the master has no dependencies there. Reuse shared assets and retain required credits. Avoid new archives, reports or asset folders per edit. Clean up only your own unneeded temporary outputs from this operation.

## Use scripts/project.py

Import `Project` from the active skill's `scripts/` directory. For reviews, use a saved native file. Create a fresh review handle after an intentional save through the host. Resolve unexpected external changes before continuing. For Blender saves, use the [Blender adapter](blender.md).

```python
from project import Project

project = Project(master_path, root=project_root)
```

Use one review context per batch. It works in any Python session with access to the saved master. Paths inside the context are temporary. In the example, still_a, still_b, clip_a and clip_b refer to verified files.

```python
from shutil import copyfile

with project.review() as batch:
    for label, still, movie in (("A", still_a, clip_a), ("B", still_b, clip_b)):
        copyfile(still, batch.path("SH010", label, frame=48))
        copyfile(movie, batch.path("SH010", label))
print(batch.folder, batch.files)
```

For a new clip, pass a path from batch.path to preview in scripts/preview.py. Providing frame selects Stills. Omitting it selects Shots. Defaults are PNG and MP4. Supply ext without the leading dot for supported alternatives. Request each path once. The context checks for all declared, nonempty files before publication. Verify media decoding independently and raise any error inside the context to abort the batch.
