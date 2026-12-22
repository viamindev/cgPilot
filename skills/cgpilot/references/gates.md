# Stage gates and returns

[stage.py](../scripts/stage.py) tracks eight steps. Audit the last active step in each group shown by `status`. Direction covers Brief and Layout, Visual covers Models and Lookdev, Motion covers Rig and Animation, Delivery covers Finish and Final. Skip empty groups. Until explicit `upgrade`, older projects keep separate audits, Brief approval and three rounds.

Run all commands from the skill folder. `$ROOT` is the project root.

```sh
python3 scripts/stage.py init "$ROOT"              # once, after the project layout exists
python3 scripts/stage.py status "$ROOT"            # active stage, what can start next
python3 scripts/stage.py enter "$ROOT" models      # prints the stage steps and round folder
python3 scripts/stage.py sheets "$ROOT" models     # one six-angle sheet per hero
python3 scripts/stage.py audit "$ROOT" lookdev     # writes the Gatekeeper's audit.md
python3 scripts/stage.py upgrade "$ROOT"           # after a version warning from status
```

`status` warns when the project was started with an incompatible cgPilot version. Tell the artist, read the release notes for that range, then run `upgrade`.

Read stage steps only from `enter`. It refuses while an earlier gate is open, which keeps later stages out of the current one.

## References first

Every build stage starts from real references and builds only after they hold. Keep reference files in `References/` and their [media rights](rights.md) separate from observation.

1. **Gather** what the stage needs, starting from the approved brief references. Assign [Scout](team.md#sourcing-assignment) for gaps.
2. **Record** `reference.md` in the round's evidence folder: each source, what it shows, what must match and what is only mood. For movement add the interval, real playback speed and events mapped to shot frames.
3. **Check** before building. Send `reference.md` and the reference images to the stage's reviewer. Save the reply as `reviews/<role>-reference.md` and replace it on each recheck. Build only after `KEEP | reference: <subject>`. A NEEDS EVIDENCE reply names what to find.
4. **Compare** at the gate. Models, Lookdev and Animation show the work beside its reference in `reference_compare.png`.

| Stage | References before building | Checked by |
| --- | --- | --- |
| Layout | Approved look references, film frames or photos for camera height, lens, horizon and staging, real sizes of key elements | Reviewer |
| Models | Per hero: photos from several sides, drawings and real dimensions, the evidence listings are compared with | Reviewer |
| Lookdev | Photos of each hero material in similar light, light for the time of day, weather and practical sources | Reviewer |
| Rig | Ranges, pivots and travel from anatomy sources, drawings, specifications or footage | Motion Reviewer |
| Animation | Continuous real-time footage of each action, machines working | Motion Reviewer |
| Finish | Grade target from the approved look references, atmosphere and glow references, recordings of the real sound sources | Reviewer |

When the artist chose to start from text only, `reference.md` records the approved look assumptions instead of look references. Real objects, materials and motion still need real references.

## Run a gate

1. **Evidence.** `stage.py plan "$ROOT" <stage> --hero ... --frames ...` writes the required file list to `Stages/<stage>/r<N>/evidence/plan.json`. Capture every listed file with the shot camera at delivery size. The list is fixed per stage, so every hero gets the same six angles whether it looks good from them or not. Reviewers see stills, not video, so every video comes with `<name>_sheet.png`: frames at a fixed step with frame numbers burned in, denser around contacts. For example, `ffmpeg -i playblast_camera.mp4 -vf "select='not(mod(n,2))',scale=320:-1,tile=8x6" -frames:v 1 playblast_camera_sheet.png` from a playblast with the frame number in its metadata stamp.
   At Models run `stage.py sheets "$ROOT" models` and send each `<hero>_sheet.png` first. The reviewer opens a single view only to settle a doubt.
2. **Blind review.** For Animation refresh the first look before diagnostics when footage changes. Give each reviewer the brief, intent and the evidence folder before the build list or your conclusions. Share the list afterwards for per-item decisions. Send evidence, never your reasoning about it. Save each reply verbatim as `reviews/<role>.md` in the round folder.
3. **Fix.** For a small fix inside the round, recapture the affected views and ask the same reviewer for a recheck. Save it as `reviews/<role>-recheck1.md`, then `-recheck2.md`. Send only changed subjects, affected contacts and enough of the frame to catch regressions. A recheck replaces that role's earlier decisions on each subject it judges, the text before the colon, so it restates every check on that subject and omits the others. After three rechecks with open findings start a new round. Each FIX or NEEDS EVIDENCE line otherwise stays open. Prioritize up to three fixes. Check [round limits](#rounds-and-artist-decisions) before running `stage.py next-round "$ROOT" <stage>`. In the new round add `--carry <IDs>` to `plan` for `reference` or Models and Rig heroes that stayed unchanged and hold only KEEP. Their evidence and decisions come along, so capture and review the rest. `completeness` always gets a fresh look, as does a hero whose defect reopened Models. A new finding on a carried ID reopens it. Recapture and return the same views to the same reviewer. `stage.py` refuses media copied unchanged from the previous round for anything that round left open, and shot views copied unchanged into the first round after a reopen.
4. **Audit only where marked.** When only the verdict is missing, run `stage.py audit "$ROOT" <stage>`. Give the Gatekeeper `audit.md`, the group's active steps, latest round folders and `Stages/state.json`. Save its reply verbatim as `gatekeeper.md` at the audit step. Resolve BLOCK before passing. A later change to evidence or reviews voids the verdict, so run `audit` again.
5. **Advance.** Run `stage.py pass "$ROOT" <stage>`. Between audits keep the planned evidence and reviewer checks. Ask the artist to approve brief and camera together at Layout, light and animation before the full render at Finish, then delivery at Final.

Reviewers end their report with one line per check, which `stage.py` reads:

```text
KEEP | completeness: all required cues read
MINOR | trim: slight variation outside focus
FIX | part_a: unsupported edge at f48
NEEDS EVIDENCE | part_b: underside hidden
```

Every build stage's reviewer opens with a decision on the [reference](#references-first), such as `KEEP | reference: left hand releases the wheel`. Rig and Animation require Motion Reviewer attribution.

The Gatekeeper ends with `VERDICT | PASS` or `VERDICT | BLOCK`.

Never write a reviewer or Gatekeeper report yourself. If a role is unavailable, follow [missing reviewers](team.md#missing-reviewers) and leave the gate open.

## Review depth

At major shot milestones, include [creative feedback](review.md#creative-review) in the artist update. Optional ideas never block a gate.

| Depth | Stages | Evidence |
| --- | --- | --- |
| Light | Layout | Solid stills through the shot camera, proxy playblast |
| Full | Models, Lookdev, Rig, Animation, Finish | Fixed angles, crops, final renderer or timed playback, specialist reviewer |
| Final | Final review | Delivery files at delivery speed, every cut and hold |

## Rounds and artist decisions

Run `check` before `next-round`. After two rounds, `pass` records a repeated cosmetic `MINOR` in `status` when role and exact check text match across both rounds. Keep critical defects as FIX and missing proof as NEEDS EVIDENCE. Neither expires. If still blocked, `next-round` escalates to the artist. Continue independent work. Record the decision with `stage.py decide "$ROOT" <stage> continue|accept-waivers|reopen --artist "<who, quote>"`. Only the artist can waive a specific finding via `stage.py waive "$ROOT" <stage> "<check text>" --artist "..."`.

## Returns

Route each FIX to the stage that owns its cause, not where it showed up. A hand clipping the wheel belongs to Rig if the weights collapse and to Animation if the pose overreaches.

| Cause | Owner |
| --- | --- |
| Camera, framing, beat timing, missing scene element | Layout |
| Shape, proportion, topology, scale, contact of static parts | Models |
| Material response, light direction, exposure, atmosphere | Lookdev |
| Deformation, joint limits, controls, skin weights | Rig |
| Poses, arcs, weight, contact over time, simulated effects | Animation |
| Passes, comp, color, sync, encoding | Finish |

`stage.py reopen "$ROOT" <owner> --reason "<finding>"` marks every dependent stage stale:

```text
Brief → Layout → Models → Lookdev ───────────┐
                        └→ Rig → Animation → Finish → Final
```

A stale stage reruns only its affected checks. Carry forward KEEP decisions whose evidence still applies. A lookdev change leaves Rig and Animation valid. A topology change reopens Lookdev and Rig.

## Local edits

A request scoped to one stage of an existing project, such as a light tweak or a retime, reopens that stage with the request as the reason and runs its gate. New scenes always start at Brief. Discussion, critique and planning change no stage.
