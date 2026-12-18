# Stage 7 · Final review

Judge the whole piece against the brief.

1. Watch the delivery at delivery speed. Record PLAYBACK REVIEWED with intervals in `playback.md`.
2. Have the Reviewer assess the whole piece blind against the brief, then per shot. Add the Anatomy Reviewer for bodies in motion.
3. [Route](../references/gates.md#returns) every FIX to its owning stage with `stage.py reopen`. Rerun from the earliest reopened stage.

## Gate · final depth

Plan evidence with `stage.py plan "$ROOT" final`. Then [the gate](../references/gates.md#run-a-gate) and the artist's approval: `stage.py pass "$ROOT" final --artist "<who, when, quote>"`. Then [deliver](../references/handoff.md#delivery).
