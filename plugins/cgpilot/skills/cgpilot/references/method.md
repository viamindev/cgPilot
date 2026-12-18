# Production checks

## First check

Judge the whole shot first. Choose the shot and frame where the proposed change is easiest to judge. Name the visible result that would justify applying it elsewhere. Reuse an existing baseline if camera, framing and display match. Try one reversible change in context. For timing or contact, inspect the shortest interval that reveals the action.

Compare before extending the change. If it works, continue through the requested scope unless the artist asked to decide first. If it fails, revise the test case. Keep shared originals intact while testing. Follow the [preview and review rules](review.md#shot-previews) for shading, motion and render limits.

## MCP sessions and batches

Use MCP for all production apps. Never bypass it through UI automation or direct project writes.

- Connect on first use and keep the verified session and document across requests for the active task when supported. Prefer the managed MCP connection. With a local stdio client, keep the same client, server process and streams alive between batches. An open app alone does not preserve that connection.
- Group ordered operations on one target up to the next decision. Check the active document, target and unsaved state, apply the related edits, then read back the result. Return changed IDs, failed steps and the evidence needed to decide. Keep saves, publishing and work on other shots outside a trial.
- Stop on the first failure. A batch can leave earlier edits applied. After a timeout, reconnect or user intervention, re-read live state and reconcile it with the requested result. Resume only missing steps. Preserve competing edits and flag unresolved conflicts.
- At task completion, release temporary clients or workers started for the task when safe. Leave the artist's apps, managed connections and unsaved work intact.

## When revisions stall

Identify what decision would change. Pick one discriminating check and compare at the intended size with the same pose, camera and view transform.

| Symptom | First check |
| --- | --- |
| A match falls apart in motion | Off-axis depth and occlusion before materials |
| A new surface looks identical | Active material, connected channel, scale and source reflection |
| A dark scene looks flat | Exposure, neutral material check, then one motivated highlight |
| Repetition persists | Vary silhouette, grouping and timing before adding geometry |
| Timing edits break effects | Drive the response from the event and invalidate only affected data |
| An incidental detail consumes the review | Remove it temporarily and reassess the frame |

If the result contradicts the diagnosis, change the hypothesis. Keep the approved baseline and stop once the decision is supported.
