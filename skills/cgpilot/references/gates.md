# Stage gates and returns

Every production stage ends at a gate. Reviewers judge the work, the Gatekeeper audits the process and [stage.py](../scripts/stage.py) refuses to pass a stage without both. Gates protect dependent work. They never replace artist approval.

Run all commands from the skill folder. `$ROOT` is the project root.

```sh
python3 scripts/stage.py init "$ROOT"              # once, after the project layout exists
python3 scripts/stage.py status "$ROOT"            # active stage, what can start next
python3 scripts/stage.py enter "$ROOT" models      # prints the stage steps and round folder
```

Read stage steps only from `enter`. It refuses while an earlier gate is open, which keeps later stages out of the current one.

## Run a gate

1. **Evidence.** `stage.py plan "$ROOT" <stage> --hero ... --frames ...` writes the required file list to `Stages/<stage>/r<N>/evidence/plan.json`. Capture every listed file with the shot camera at delivery size. The list is fixed per stage, so every hero gets the same six angles whether it looks good from them or not.
2. **Blind review.** Give each reviewer the brief, intent and the evidence folder before the build list or your conclusions. Share the list afterwards for per-item decisions. Send evidence, never your reasoning about it. Save each reply verbatim as `reviews/<role>.md` in the round folder.
3. **Fix.** Each FIX or NEEDS EVIDENCE line stays open. Fix up to three per round, run `stage.py next-round "$ROOT" <stage>`, recapture and return the same views to the same reviewer.
4. **Audit.** When `stage.py check` shows no open decisions, give the Gatekeeper the stage name, round folder, stage steps and `Stages/state.json`. Save the reply verbatim as `gatekeeper.md`. A BLOCK lists what is missing. Fix it and audit again.
5. **Pass.** `stage.py pass "$ROOT" <stage>` checks the evidence files, the decisions and the PASS verdict, then opens the next stages.

Reviewers end their report with one line per check, which `stage.py` reads:

```text
KEEP | motel facade: silhouette and scale
FIX | sedan: rear wheel floats 4 cm above asphalt at f48
NEEDS EVIDENCE | roof tiles: surface response without a beauty
```

The Gatekeeper ends with `VERDICT | PASS` or `VERDICT | BLOCK`.

Never write a reviewer or Gatekeeper report yourself. If a role is unavailable, follow [missing reviewers](team.md#missing-reviewers) and leave the gate open.

## Review depth

| Depth | Stages | Evidence |
| --- | --- | --- |
| Light | Layout | Solid stills through the shot camera, proxy playblast |
| Full | Models, Lookdev, Rig, Animation, Finish | Fixed angles, crops, final renderer or timed playback, specialist reviewer |
| Final | Final review | Delivery files at delivery speed, every cut and hold |

## Rounds and artist decisions

After three rounds without a pass, `next-round` escalates. Give the artist the open findings, evidence and options, then record the answer with `stage.py decide "$ROOT" <stage> continue|accept-waivers|reopen --artist "<who, quote>"`. Only the artist waives a check: `stage.py waive "$ROOT" <stage> "<check text>" --artist "..."`.

## Returns

Route each FIX to the stage that owns its cause, not where it showed up. A hand clipping the wheel belongs to Rig if the weights collapse and to Animation if the pose overreaches.

| Cause | Owner |
| --- | --- |
| Camera, framing, beat timing, missing scene element | Layout |
| Shape, proportion, topology, scale, contact of static parts | Models |
| Material response, light direction, exposure, atmosphere | Lookdev |
| Deformation, joint limits, controls, skin weights | Rig |
| Poses, arcs, weight, contact over time | Animation |
| Passes, comp, color, sync, encoding | Finish |

`stage.py reopen "$ROOT" <owner> --reason "<finding>"` marks every dependent stage stale:

```text
Brief → Layout → Models → Lookdev ───────────┐
                        └→ Rig → Animation → Finish → Final
```

A stale stage reruns only its affected checks. Carry forward KEEP decisions whose evidence still applies. A lookdev change leaves Rig and Animation valid. A topology change reopens Lookdev and Rig.

## Local edits

A request scoped to one stage of an existing project, such as a light tweak or a retime, reopens that stage with the request as the reason and runs its gate. New scenes always start at Brief. Discussion, critique and planning change no stage.
