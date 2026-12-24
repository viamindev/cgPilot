# Production checks

## First check

Judge the whole shot first. Choose the shot and frame where the proposed change is easiest to judge. Name the visible result that would justify applying it elsewhere. Reuse an existing baseline if camera, framing and display match. Try one reversible change in context. For timing or contact, inspect the shortest interval that reveals the action.

Compare before extending the change. If it works, continue through the requested scope unless the artist asked to decide first. If it fails, revise the test case. Keep shared originals intact while testing. Follow the [preview and review rules](review.md#shot-previews) for shading, motion and render limits.

## Run local

On Windows use native PowerShell and `py -3 -X utf8` (or Python 3.11+ on PATH) for `python3` examples. Quote absolute paths, set variables with `$env:NAME`, and keep the client, MCP and apps on the same host. Prefer local NTFS for hard links. Check each app before use.

Run the lead on the machine that runs the production apps: Claude Code in its terminal or desktop app, a Remote Control session there, or a local Codex. The local session edits Blender, Craft apps and project files, renders and compares, and searches the web for references and assets itself.

A cloud session reaches that machine through a relay, pays a network round trip on every call and copies every render before anyone sees it. Use one only by choice for long research, reference gathering, planning or review, for example while the machine renders. Before the first edit in a production app, hand the task to a local session with the project path, active stage and open findings.

## MCP sessions and batches

Use MCP for all production apps. Never bypass it through UI automation or direct project writes.

- Connect on first use and keep the verified session and document across requests for the active task when supported. Prefer the managed MCP connection. With a local stdio client, keep the same client, server process and streams alive between batches. An open app alone does not preserve that connection.
- In a client without a code mode, send one bounded batch per call through [blender_batch.py](../scripts/blender_batch.py): edit, snapshot and compare together.
- Group ordered operations on one target up to the next decision. Check the active document, target and unsaved state, apply the related edits, then read back the result. Return changed IDs, failed steps and the evidence needed to decide. Keep saves, publishing and work on other shots outside a trial.
- Stop on the first failure. A batch can leave earlier edits applied. After a timeout, reconnect or user intervention, re-read live state and reconcile it with the requested result. Resume only missing steps. Preserve competing edits and flag unresolved conflicts.
- At task completion, release temporary clients or workers started for the task when safe. Leave the artist's apps, managed connections and unsaved work intact.

## Context budget

Every image, log line and reply is paid for again on each later call. Keep full-quality evidence on disk and bring in what the next decision needs.

- Open a full-density crop to judge fine detail or settle a suspected defect. Reopen an image only after it changes.
- Send long logs and dumps to `Cache/` and search them there.
- When a stage passes, write open decisions to the [project record](../assets/PROJECT.md) and suggest that the artist compact or start a new session. `status` and `enter` restore the stage from disk.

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
