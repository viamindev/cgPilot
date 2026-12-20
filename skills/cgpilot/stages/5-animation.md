# Stage 5 · Animation

Starts after Rig passes. Lookdev can still be open.

1. [References first](../references/gates.md#references-first): [motion references](../references/production.md#motion-references) for everything that moves. Record source, interval, real speed and events mapped to shot frames. Block only after the Motion Reviewer's `KEEP | reference: <action>`.
2. Block root travel and contacts, then poses, then breakdowns. Keep layout beats.
3. Check [weight and inertia](../references/production.md#weight-and-inertia) and [contact](../references/production.md#contact-that-survives-revisions) between keys.

## Gate · full depth

Plan evidence with `stage.py plan "$ROOT" animation`: playback at delivery speed from the shot camera and one alternate view, worst frames as stills, `reference.md` and `reference_compare.png` with reference and animation side by side at the same events.

Review: Motion Reviewer for everything that moves, Reviewer for framing, staging and readability. Both must judge the playback separately from the reference. Then [the gate](../references/gates.md#run-a-gate).
