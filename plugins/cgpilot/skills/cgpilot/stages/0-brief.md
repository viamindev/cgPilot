# Stage 0 · Brief

Turn an idea or reference into an approved brief. Production stays closed until this gate passes.

1. **Choose the starting point.** For a new piece without attached images, open with one choice and recommend references. Say why in one line: a photo or film frame pins down camera, light, materials, scale and mood that words leave open, so the first layout lands closer and fewer rounds fail.
   - **References** (recommended): photos, film frames, artwork or the artist's own sketches.
   - **Text, then references**: interview from the prompt, then [Scout finds look references](../references/team.md#look-references) for the artist to pick before Layout.
   - **Text only**: continue from the interview. Record in the brief that look and scale rest on assumptions.
2. [Interview](../references/interview.md) from intent to detail. Skip known answers.
3. For each reference, separate what must match from mood. Note landmarks, light, materials and motion worth matching. Save the approved references in `References/`. Every later stage starts from them.
4. Write the brief in the [project record](../assets/PROJECT.md#brief-and-decisions): intent, delivery, fixed choices, assumptions and open decisions.
5. Decide which stages apply. Skip Rig when nothing deforms or articulates and Animation for stills with `stage.py skip "$ROOT" rig --reason "..."`.

## Gate · artist

The artist approves the brief in their own words. Record it: `stage.py pass "$ROOT" brief --artist "<who, when, quote>"`.
