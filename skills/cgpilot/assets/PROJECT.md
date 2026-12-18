# Project record

<!-- cgPilot project layout v1 -->

Keep this record local. Use root-relative paths. Link existing registers and omit irrelevant sections.

## Brief and decisions

Intent, delivery, fixed choices, exclusions, assumptions, resource limits and pending approvals. List the approved references in `References/` and what each must match.

## Stages

`Stages/state.json` holds stage status, rounds, waivers and history. Run `scripts/stage.py status` instead of copying it here. Record artist decisions behind waivers and escalations below.

## Sequence and working paths

Record FPS, units, color, frame convention, total duration, locks and the final hold or loop. Keep stable IDs in edit order. For EffectCraft, record the active edit and each shot’s project path and composition version.

| Shot | Edit and source ranges | Master in Scenes/, camera or comp | Purpose, action and next cue | Status and review |
| --- | --- | --- | --- | --- |

For movement, note reference source, time range, playback speed, key events and timing assumptions. Track rig controls, load, contacts, free motion and cache invalidation.

## Model reviews

| Model and use | Reviewer, view and stage | Quality /10 | KEEP, FIX or NEEDS EVIDENCE | Observation, fix and recheck |
| --- | --- | --- | --- | --- |

Record artist approvals separately.

## Sources and dependencies

Link existing credits or track assets here. Use YES, CONDITIONAL, NO or UNKNOWN for each rights decision.

| Asset, path and use | Creator, source, terms and date | Commercial output | Source handover | Credits, changes, limits and remedy |
| --- | --- | --- | --- | --- |

## Production and handoff

- Quality target, engine/version/device, native settings, exceptions and measured cost.
- Shot, render channels, comp, audio, edit and review versions. Note dimensions, alpha, blur, sync and handles.
- Evidence for links, file presence, metadata, decoding and playback. Specify reviewed intervals.
- Handoff result by app version, settings, format and channels. Approvals, open issues and next check.
