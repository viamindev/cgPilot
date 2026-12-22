# Stage 7 · Final review

Judge the whole piece against the brief.

1. Watch the delivery at delivery speed. Record PLAYBACK REVIEWED with intervals in `playback.md`. Verify the files you will deliver again into `delivery_check.md`: FILE PRESENT, METADATA VERIFIED and DECODE VERIFIED.
2. Have the Reviewer assess the whole piece blind against the brief and the approved references in `References/`, as a scored `frame` decision, then per shot. Add the Motion Reviewer when anything moves.
3. [Route](../references/gates.md#returns) every FIX to its owning stage with `stage.py reopen`. Rerun from the earliest reopened stage.

## Gate · final depth

Plan evidence with `stage.py plan "$ROOT" final`. Then [the gate](../references/gates.md#run-a-gate) and the artist's approval: `stage.py pass "$ROOT" final --artist "<who, when, quote>"`. Then [deliver](../references/handoff.md#delivery).
