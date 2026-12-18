# Stage 0 · Brief

Turn an idea or reference into an approved brief. Production stays closed until this gate passes.

1. [Interview](../references/interview.md) from intent to detail. Skip known answers.
2. For references, separate what must match from mood. Note landmarks, light, materials and motion worth matching.
3. Write the brief in the [project record](../assets/PROJECT.md#brief-and-decisions): intent, delivery, fixed choices, assumptions and open decisions.
4. Decide which stages apply. Skip Rig when nothing deforms and Animation for stills with `stage.py skip "$ROOT" rig --reason "..."`.

## Gate · artist

The artist approves the brief in their own words. Record it: `stage.py pass "$ROOT" brief --artist "<who, when, quote>"`.
