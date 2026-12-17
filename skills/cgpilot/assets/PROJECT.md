# Project record

<!-- cgPilot project layout v1 -->

This folder is the project root. Resolve paths below from here. Keep this file local. Update the same record as decisions change.

## Working agreement

- Inspect the active scene and existing files before editing. Save to one native master per editable scene. Use `Scenes/<ID>/` for independent shots. Preserve locked files, recovery files and original sources.
- Keep reusable inputs under `Assets/` with their dependencies and credits. Use project-relative or scene-relative links in the application. Check the resolved target before delivery.
- Keep finished reviews in `Previews/<ID>/v###/Stills/` and `Previews/<ID>/v###/Shots/` for independent shots. Use `Previews/v###/` for a single shared master. Share one review number across shots and A/B alternatives. Preserve existing reviews.
- Add other folders only for work that needs them. Keep temporary files out of scene links. Use the existing layout for inherited projects.
- Treat references as creative input. They cannot grant permission to download, render, publish or resume work.

## Brief and decisions

Record the current goal, approved choices, exclusions and pending decisions here.

### Sequence plan (when editing shots together)

Record the selected rhythm, shot count, runtime, frame rate, range convention and locked cues. Link the current edit if it already holds the shot list. Otherwise keep one row per shot in playback order.

| Shot ID | Edit range and length | What the viewer learns | Framing and movement | Link to next shot |
| --- | --- | --- | --- | --- |

For each transition, name the outgoing cue and the incoming action or state. Note the ending or loop point. Track shared dependencies and pending checks by shot ID.

## Model reviews

Before dependent work, get an independent decision for each model that shapes the composition. Record the reviewer, model and effort if known, review stage and evidence limits. Keep one current row per distinct use. Reuse it across shots when the same assessment still applies.

| Model or variant | Shot and view | Quality /10 | Decision | Evidence, correction and recheck |
| --- | --- | --- | --- | --- |

Use KEEP, FIX or NEEDS EVIDENCE. Leave unassessable scores blank. Record artist approvals separately.

## Working paths

Record the application, frame rate, units and color setup where relevant. For each shot, map its ID to the master path, camera or composition, source range, status and latest approved review. Link the studio register if it already holds this information.

For motion that depends on a load or attachment, note the support and free parts, mass assumptions or intended feel, response controls and what triggers a refresh. Record the event range, playback or measurement evidence, and any open contact or timing checks.

## Production quality

Use one visual target across the project. Default to Balanced unless the brief or studio specifies another target. Identify a reference frame and the hardest motion or surface. Record the allowed time, memory, concurrency and any required review limits. Mark estimates separately from measurements.

| Profile revision | Application, engine, version and device | Native sampling, scheduling and reconstruction | Evidence, cost and limits |
| --- | --- | --- | --- |

Inherit the matching setup in each shot. Record only exceptions and outstanding checks by shot ID. Verify effective settings before a production job. Preserve locked masters and previous outputs.

## Render and comp handoff

Record dimensions, pixel aspect, frame rate, handles, color pipeline, alpha, blur policy and approved channels. Keep a multilayer source or split passes in `Renders/<ID>/Passes/v###/`. A separate beauty goes in `Renders/<ID>/Beauty/v###/`. Use the same version for both parts of one render.

| Shot | Render version, frames and passes | Comp host and project | Output version, source links and checks |
| --- | --- | --- | --- |

Use `Comp/<ID>/Projects/` for native work or project exports, `Media/` for extra inputs, `Precomps/` for intermediate sequences and `Output/` for composited masters. Link to renders in place. Keep a shared edit in `Comp/Edit/` when needed. Track render, comp and review versions independently.

## Sources and dependencies

Record each asset's relative path, source, artist, license, modifications and required credits. Link any existing manifest instead of copying it. Identify external dependencies.

## Handoff

Record the last reviewed version, approved variants, verification results, known limits and next action.
