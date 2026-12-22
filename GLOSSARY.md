# Glossary

Terms used across the skill, agents and docs. One definition each.

| Term | Meaning |
| --- | --- |
| Lead | The one agent that edits scenes, captures evidence, runs `stage.py` and talks to the artist. |
| Helper | Any read-only subagent: Reviewer, Motion Reviewer, Gatekeeper or Scout. Helpers never edit, render or download. |
| Artist | The person directing the work. Only the artist approves a brief, a camera, the final render or a delivery, waives a check or decides after two rounds. |
| Stage | One step of production: Brief, Layout, Models, Lookdev, Rig, Animation, Finish, Final review. |
| Gate | An audit of Direction, Visual, Motion or Delivery at its last active step. |
| Reference | Real photos, film frames, drawings, measurements, footage or recordings a stage builds from. Recorded in `reference.md` and kept by the reviewer before work starts. |
| Round | One attempt at a gate, stored in `Stages/<stage>/r<N>/`. After two rounds carry repeated cosmetic notes and escalate remaining blockers. |
| Carried subject | A reference or unchanged hero whose KEEP and evidence move to the next round through `plan --carry`. |
| Audit packet | `audit.md`, the file facts, decisions and events `stage.py audit` collects for the Gatekeeper. |
| Evidence plan | The file list `stage.py plan` writes for a round. Every listed file must exist before the gate can pass. |
| Hero | A model that carries the shot. Heroes get six fixed angles and a wireframe at Models. |
| Look frame | `look_frame.png`: the shot in the final renderer with light, sky and materials, rough at Layout and graded at Finish. Judged beside the reference. |
| Zone | A noticeable area outside the heroes, such as sky, ground or hills. Gets its own crop and scored decision. |
| Quality floor | The 7/10 minimum for the whole frame, heroes, zones, light and materials. Only the artist can waive it. |
| Elements list | `elements.md` from Layout: every element the frame needs, marked hero, support or zone. |
| OpenEXR | Image format that can store multiple render passes in one file. |
| HALF | A 16-bit floating-point channel in OpenEXR. |
| Cryptomatte | Selection data with 32-bit identifiers. Store it as 32-bit float. Use ordinary mattes when the comp host cannot read it. |
| Manifest | `manifest.json`, a read-only dump of scene objects, materials, rigs and render settings. |
| KEEP | A reviewer decision that clears one check for the current stage only. |
| MINOR | Cosmetic finding carried forward after the same role repeats the exact line in two consecutive rounds. |
| FIX | A visible defect that blocks the gate until corrected and rechecked by the same role. |
| NEEDS EVIDENCE | A judgment the supplied files cannot support. Blocks the gate until the missing view arrives. |
| Verdict | The Gatekeeper's last line, `VERDICT \| PASS` or `VERDICT \| BLOCK`. |
| Waiver | An artist decision to accept one open check for one round. |
| Owner stage | The stage whose work caused a finding. Fixes return there. |
| Stale | A passed stage whose inputs changed when an earlier stage reopened. It reruns only affected checks. |
| Beauty | A frame from the final renderer with production light, shaders and color transform. |
