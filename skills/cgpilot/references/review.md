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

## Independent model review

Start with the complete view at delivery size. Ask the reviewer where the eye goes and which elements compete with the intended subject. Review each model that carries the composition once its role and placement can be judged. This applies to custom work, purchases, scans, reused models and adaptations. Respect an explicit artist override and any locked shots.

Judge at the current stage. A layout review can cover several models in one frame. Defer surface work until the composition calls for it. If incidental dressing looks artificial, check the frame without it first. A model removed from use needs no further review. For photoreal work, inspect the closest intended view for faceting, repeated shapes and broken highlights before accepting a lighter mesh.

**What counts.** If removing or replacing it would change where the eye goes, the silhouette, scale, action, depth or credibility of the scene, include it. A small focal prop can matter more than an entire background. Treat a connected assembly as one model unless a part has a distinct role. Review shared geometry once, then inspect representative placements and each visibly different variant. Sample incidental dressing together. Reopen a decision when the asset, contact, closest view or use changes materially.

1. **Show the use.** Match the reference, shot camera and closest important view. Pair an existing shot frame with a [rendered asset still](#standalone-asset-stills) when assessing surface quality. Add a useful second angle for depth, attachment or contact when needed. Supply the intended style, shot ID, model list, viewing mode and constraints to one [independent reviewer](team.md#independent-review). Batch related assets in one request. Preserve a decision for each.
2. **Assess visible quality.** Compare silhouette, proportions, scale, construction, connections, contact, surface detail, wear and the role in the frame. Judge realism against the brief, including intentional stylization. Score visible realism and quality out of ten. A 5 indicates distracting defects, 7 a credible read with visible weaknesses, 9 a convincing result at the intended distance. Leave the score blank if the subject cannot be assessed. Cite a view and an observation for every score.
3. **Decide before advancing.** A score is descriptive. Any visible defect that undermines the intended use blocks dependent work, even at 9/10. Prioritize up to three corrections at a time. Preserve further open findings. The lead checks the evidence and makes the smallest useful fixes. Have the reviewer verify the affected views again. Continue unrelated work in parallel.

| Decision | Next action |
| --- | --- |
| KEEP | The model can proceed for this use and stage. Preserve any separate artist approval requirement. |
| FIX | Identify the defect and its location. Correct it and repeat the affected check before dependent work. |
| NEEDS EVIDENCE | Obtain the smallest permitted view or measurement that answers the open question. Keep this decision pending. |

Use the [project record](../assets/PROJECT.md#model-reviews) or an existing studio tracker. Include the model, use, view, score, decision, observation, correction and recheck. Keep final shading and motion open when only flat stills are available. That limitation alone need not block an evidenced geometry decision.

If independent review is unavailable, follow the [team fallback](team.md#independent-review). A review assignment alone gives the reviewer no permission to render, start another scene application or upload files.

## Standalone asset stills

For an individual asset presentation or material check, the lead uses the project's production renderer at final still quality. In [Blender](blender.md#asset-inspection) use Cycles by default when the production engine is open. Keep the shot's motion preview policy separate. A viewport movie and a rendered asset still can belong to the same review.

- Use the real mesh, render modifiers, assigned shaders, full-resolution textures, mapping, normal and displacement settings, and production color transform. Show the closest meaningful distance. Choose a neutral light with a raking reflection that reveals scale, roughness and relief. Keep a useful contact surface, working practicals and reflection sources. Label any lighting or framing difference from the shot.
- Reuse a suitable existing beauty. Otherwise isolate the subject and capture one still per meaningful change. Keep assemblies together when each surface can be judged. Prefer a native-resolution crop over lowering material quality. Avoid unrelated scenery, repeated full frames and animation renders.
- Have Reviewer check the result at intended size and 1:1 where needed. Look for wrong texture scale or direction, stretching, repeats, seams, excessive smoothing, clipped highlights, inconsistent wear, shading artifacts and contact. Separate model construction from material quality in the findings. A studio still cannot establish final shot integration.
- Honor any broader render prohibition. If final evidence is missing, record NEEDS EVIDENCE for surfaces and explain what remains open. Never label a viewport grab, draft render, proxy or generated illustration as a final material check.

## One working file per editable scope

Use one stable native master for each independently edited scene or shot under the [project layout](layout.md#multiple-shots). Verify the open path and any external edits before saving. Keep one rotating recovery copy where supported. Preserve unsaved work, locked shots and vendor originals. Use the native save operation and one writer. Separate versions of the same master require a request. Clarify the target when several masters are plausible.

## One version per shared review

```text
Workshop/
  Scenes/SH010/Workshop.<native-extension>
  Previews/
    SH010/v003/
      Stills/
        SH010_v003_A_f0048.png
        SH010_v003_B_f0048.png
      Shots/
        SH010_v003_A.mp4
        SH010_v003_B.mp4
    SH020/v003/Shots/SH020_v003_A.mp4
```

- Assign one increasing number per completed project review, starting with v001. Share the number across participating shot folders. Keep a single shared master or legacy layout at `Previews/v###/` where appropriate. Include both old and new locations when choosing the next number. Never replace a published version. Drafts, scene saves and resending the same files do not consume numbers.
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

Use the master for a participating shot. Pass each registered shot ID to `batch.path` in the same context to publish related media across shot folders. `batch.folder` points at the master's review folder. `batch.files` lists all final paths. Do not start a separate batch per shot or variant.

For a new clip, pass a path from batch.path to preview in scripts/preview.py. Providing frame selects Stills. Omitting it selects Shots. Defaults are PNG and MP4. Supply ext without the leading dot for supported alternatives. Request each path once. The context checks for all declared, nonempty files before publication. Verify media decoding independently and raise any error inside the context to abort the batch.
