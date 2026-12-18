<h1 align="center">cgPilot</h1>

<p align="center">
  <strong>Build cinematics with open-source tools.</strong><br>
  A skill for Codex and Claude Code.
</p>

<p align="center">
  <a href="#the-pipeline">Pipeline</a> ·
  <a href="#decision-paths">Decision paths</a> ·
  <a href="#quick-start"><strong>Quick start</strong></a> ·
  <a href="README.ru.md" lang="ru">Русский</a>
</p>

<p align="center">
  <a href="docs/images/alder-creek-final.webp"><img src="docs/images/alder-creek-final.webp" width="100%" alt="A black Impala turns toward Alder Creek Motel. Red taillights and amber windows reflect on wet asphalt."></a><br>
  <sub><strong>Alder Creek Motel</strong> &nbsp; · &nbsp; Blender Cycles + EffectCraft</sub>
</p>

<p align="center"><strong>cgPilot takes an AI agent through the full CG production cycle,<br>from brief to finished shot.</strong></p>

<p align="center"><sub>Brief &nbsp;→&nbsp; Layout &nbsp;→&nbsp; Models &nbsp;→&nbsp; Lookdev &nbsp;→&nbsp; Rig &nbsp;→&nbsp; Animation &nbsp;→&nbsp; Render and post &nbsp;→&nbsp; Final review</sub></p>

Each stage starts from real references and closes only after independent review: reviewers compare the result with the reference, and the Gatekeeper checks that every render and report is in place. Assets are sourced with their usage rights checked.

An AI agent can do a lot in Blender, but on its own it works in one pass and decides for itself when to stop. cgPilot adds what every CG studio relies on: **references before work, independent review and sign-off at each stage.** A mistake is caught at the stage where it appeared, before it reaches the final render.

| | Agent alone | Agent with cgPilot |
|---|---|---|
| **What things look like** | From memory | From photos, footage and dimensions |
| **Who checks the work** | The agent itself | Independent reviewers |
| **When it is done** | When it looks fine | When renders and reference comparisons back it up |
| **Asset rights** | Not checked | Checked for each asset |

## Built with cgPilot

<p align="center">
  <a href="docs/images/alder-creek-breakdown.webp"><img src="docs/images/alder-creek-breakdown.webp" width="100%" alt="The motel, trees and cars drop into place. A wireframe reveals the geometry before shading and the final grade."></a><br>
  <sub><strong>Shot breakdown</strong> &nbsp; · &nbsp; From layout to final grade</sub>
</p>

Cars, roadside props and layers of trees give the shot depth. PBR maps shape the reflections on wet asphalt, timber and roof tiles. EffectCraft handles the final grade.

### One turn, two views

<p align="center">
  <a href="docs/images/alder-creek-steering.webp"><img src="docs/images/alder-creek-steering.webp" width="55.65%" alt="Driver’s view of both hands changing grip through a turn."></a>
  <a href="docs/images/alder-creek-framing.webp"><img src="docs/images/alder-creek-framing.webp" width="42.4%" alt="Side view of the hands and wheel. The orange outline shows the camera’s field of view."></a><br>
  <sub><strong>Driver’s view</strong> &nbsp; / &nbsp; <strong>Side view</strong> with camera framing</sub>
</p>

Watch the hand that lets go. The other hand takes the load while the free hand swings around and settles on the rim. The side view reveals **wrist angles, fingertip contact and inertia** beyond the camera frame.

## The pipeline

Build, light, animate and render each shot in **Blender**. Composite render passes, mask individual objects and grade the image in **EffectCraft**. Design and mix the sound in **SoundCraft**, then cut the sequence in **FilmCraft**.

You approve the **brief, camera and final delivery**. Only the **Lead** edits the scene. Four specialists research assets and review the work independently.

**Every stage starts from real references.** Before building, the Lead gathers what that stage needs: camera and staging frames, photos and dimensions of each hero, material and light photos, motion footage, a grade target and sound recordings. A reviewer confirms they hold before work begins, and the gate stays closed without that decision.

<p align="center"><a href="docs/images/flow-en.svg"><picture><source media="(max-width: 640px)" srcset="docs/images/compact-flow-en-mobile.svg"><img width="94%" src="docs/images/compact-flow-en.svg" alt="Full flowchart from brief to delivery. Diamonds mark decisions. Dashed arrows lead back to a correction. A section shows that every stage starts from references a reviewer keeps, and fixes are captured again."></picture></a></p>

[Open the full-size flowchart](docs/images/flow-en.svg)

<details>
<summary><strong>Team and overview</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/stages-en-compact.svg">
  <img src="docs/images/stages-en.svg" width="90%" alt="Brief, Layout and Models lead to Lookdev alongside Rig and Animation. Both branches feed Finish and Final review. Scout researches for the Lead. Reviewer and Motion Reviewer return findings to the Lead. Gatekeeper audits the record. A bracket notes that every stage starts from references a reviewer keeps.">
</picture>
</p>

</details>

The **Reviewer** judges how every stage looks: camera and staging, the whole shot before single models, light and materials in the final renderer, then render, comp and edit. The **Motion Reviewer** checks anything that bends, turns or moves. It covers people and animals down to an isolated hand, and mechanisms from a door hinge to steering and suspension. It always starts from **real reference**: footage of the same action, speed and load, or the real machine's specifications, checked against its own web research. Without reference that holds, motion stays open.

A `FIX` sends the Lead back to the cause for a correction and a matched recheck. `NEEDS EVIDENCE` calls for the missing view. The **Gatekeeper** audits the files and decisions. A `BLOCK` keeps the stage open.

<details>
<summary><strong>Models and reasoning effort by role</strong></summary>

| Role | Codex | Claude Code |
| --- | --- | --- |
| <sub>Lead</sub> | GPT-6.3 Astra<br><sub>persistent</sub> | Opus<br><sub>medium or high</sub> |
| <sub>Scout</sub> | [Astra · medium](agents/cgpilot_scout.toml) | [Sonnet · medium](agents/cgpilot-scout.md) |
| <sub>Reviewer</sub> | [Astra · medium](agents/cgpilot_reviewer.toml) | [Opus · medium](agents/cgpilot-reviewer.md) |
| <sub>Motion Reviewer</sub> | [Astra · high](agents/cgpilot_motion_reviewer.toml) | [Opus · high](agents/cgpilot-motion-reviewer.md) |
| <sub>Gatekeeper</sub> | [Astra · medium](agents/cgpilot_gatekeeper.toml) | [Sonnet · medium](agents/cgpilot-gatekeeper.md) |

[Role names and commands](docs/install.md#roles) · [Model choices and fallbacks](skills/cgpilot/references/models.md)

</details>

### From source to close-up

The Lead checks the project and shared library first. **Scout** researches missing models and PBR textures separately. Model searches start on Fab Free and can extend to **any permitted source**, from stock sites to an artist’s own catalog. Check commercial use and source redistribution separately.

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/assets-en-compact.svg">
  <img src="docs/images/assets-en.svg" width="90%" alt="Look for models and PBR textures locally, then have Scout search any permitted source. Check rights and fit, reuse or adapt a match, and model only missing geometry. A wheel illustrates research, clearance, shader inputs and texture resolution.">
</picture>
</p>

**How much detail survives a 4K map?** Lettering that uses one eighth of a 4096-pixel texture has 512 pixels across it. If the camera shows it 800 pixels wide, the Lead checks UV coverage, the lettering mask and filtering at delivery size.

<details>
<summary><strong>Listing, model and shader checks</strong></summary>

1. **Before download.** Scout compares the listing with photographs, drawings and demonstrations. Check proportions, moving parts, file formats, advertised maps and dimensions. Record the creator, terms, restrictions and a viable fallback.
2. **On import.** The Lead inspects a copy of the native file. Check units, axes, dependencies, control mesh, modifiers, normals and UVs. Test clearances through the entire motion, including the extremes.
3. **In the shader.** The Lead traces the active material output to each connected texture. Check color profiles, channel packing, normal orientation, gloss-to-roughness conversion and displacement scale.
4. **In the final renderer.** Compare actual map dimensions with screen coverage. The Reviewer checks highlights, seams and fine detail in a beauty crop. After a fix, repeat the same crop and review the whole shot.

[Source order and file inspection](skills/cgpilot/references/assets.md#source-order) · [Asset rights](skills/cgpilot/references/rights.md)

</details>

## Decision paths

Follow the code at the end of each arrow. For example, a missing highlight at final review goes through **G1 → G3**. A shader issue returns to **D1**. A compositing issue returns to **H2**. Approved animation carries forward.

<details>
<summary><strong>A · Request, brief and camera</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/a-en-compact.svg">
  <img src="docs/images/routes/a-en.svg" width="100%" alt="A1 What do you need? A2 Where does the look come from? A3 Is the edit locked? A4 Approve the brief? A5 Camera and proxies at scale A6 Frame and element list ready?">
</picture>
</p>

</details>

<details>
<summary><strong>B · Search, substitutes and rights</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/b-en-compact.svg">
  <img src="docs/images/routes/b-en.svg" width="100%" alt="B1 What must read in the shot? B2 Is there a local match? B3 Can we search the web? B4 Compatible source available? B5 Output and source rights? B6 Can we use a similar asset or part? B7 Can we acquire and open the file? B8 Terms and any cost approved? B9 Which stage needs these maps?">
</picture>
</p>

</details>

<details>
<summary><strong>C · Model inspection and fit</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/c-en-compact.svg">
  <img src="docs/images/routes/c-en.svg" width="100%" alt="C1 Source inspected? C2 Does the mesh need work? C3 Does smoothing help the silhouette? C4 Correct contact and clearance? C5 Does the whole scene read? C6 Enough views of each hero?">
</picture>
</p>

</details>

<details>
<summary><strong>D · Shaders, maps and light</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/d-en-compact.svg">
  <img src="docs/images/routes/d-en.svg" width="100%" alt="D1 What feeds the shader output? D2 Are channels interpreted correctly? D3 Enough detail in the closest view? D4 Current final-renderer beauty? D5 What does the beauty reveal? D6 What fraction covers the feature?">
</picture>
</p>

</details>

<details>
<summary><strong>E · Rig and motion</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/e-en-compact.svg">
  <img src="docs/images/routes/e-en.svg" width="100%" alt="E1 Does the shot need a rig? E2 What moves? E3 Full range clean? E4 Is animation in scope? E5 Usable motion reference? E6 What happens between keys? E7 Can we see the whole action?">
</picture>
</p>

</details>

<details>
<summary><strong>F · Independent review and returns</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/f-en-compact.svg">
  <img src="docs/images/routes/f-en.svg" width="100%" alt="F1 All planned evidence ready? F2 Who reviews the evidence? F3 Decision for each check? F4 Process audit complete? F5 Another round available? F6 After three rounds, what next? F7 Does this need artist approval? F8 Independent substitute available?">
</picture>
</p>

</details>

<details>
<summary><strong>G · Root cause and rechecks</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/g-en-compact.svg">
  <img src="docs/images/routes/g-en.svg" width="100%" alt="G1 What caused the finding? G2 Where does the shape error originate? G3 Is the defect in the beauty? G4 Where does motion break? G5 Did the shot itself change?">
</picture>
</p>

</details>

<details>
<summary><strong>H · Rendering, comp and delivery</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/h-en-compact.svg">
  <img src="docs/images/routes/h-en.svg" width="100%" alt="H1 Which passes are needed? H2 Test frame round-trips correctly? H3 What does delivery require? H4 Files and metadata match? H5 Does every frame decode? H6 How does full-speed playback hold? H7 What may be delivered?">
</picture>
</p>

</details>

<details>
<summary><strong>P · Stage routing</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/p-en-compact.svg">
  <img src="docs/images/routes/p-en.svg" width="100%" alt="P1 What does stage status show? P2 Models passed. What applies? P3 Are both branches settled? P4 Which stage just passed?">
</picture>
</p>

</details>

[Stages and roles](docs/stages.md) · [Return rules](skills/cgpilot/references/gates.md#returns)

## Quick start

macOS or Linux, Python 3.11+, Blender connected through MCP.

**Claude Code** · all roles in one session

```sh
git clone https://github.com/viamindev/cgPilot.git "$HOME/developer/cgPilot"
claude --plugin-dir "$HOME/developer/cgPilot"
```

Type `/cgPilot:cgpilot` and your brief.

**Codex** · planning and critique

```text
$skill-installer install https://github.com/viamindev/cgPilot/tree/main/skills/cgpilot
```

Type `$cgpilot` and your brief. Stage gates need the [full setup](docs/install.md#full-setup-with-all-roles).

**Example brief**

> A black sedan turns off the highway into a motel lot. Rain is heard before the car appears. Hold on the red reflections. One six-second shot, 16:9, 4K.

## Roadmap

- **Simulations**: cloth, hair and fur, liquids, particles such as rain, snow and dust, smoke, fire and destruction, all with physically correct behavior. Each follows the same stages: real references first, then independent review.
- **Characters**: facial animation and lip sync to dialogue. Motion capture import, cleanup and retargeting, including capture from video.
- **VFX**: camera tracking and CG integrated into live-action footage. Photogrammetry and Gaussian splats for scanned assets.
- **Color and delivery**: ACES/OCIO and HDR, with delivery presets for YouTube, vertical 9:16 and cinema.
- **Rendering**: cloud and batch rendering of long sequences with time and cost estimates.
- **Sequences**: several shots with shared assets, continuity between shots, storyboards and animatics.
- **Music and voice**: licensed or generated music, voiceover and subtitles.
- **DaVinci Resolve**: working rules for editing, color grading and compositing.
- **Platforms**: Windows support. Gemini CLI, Cursor and GitHub Copilot alongside Codex and Claude Code.
- **Examples**: more sample projects in other genres, with video breakdowns.

## Documentation

[Installation](docs/install.md) · [Stages and gates](docs/stages.md) · [Production guide](docs/guide.md) · [Glossary](GLOSSARY.md) · [Contributing](CONTRIBUTING.md)

---

<p align="center">
  <strong>Free and open-source production tools</strong><br>
  Blender · EffectCraft · FilmCraft · SoundCraft · Python · FFmpeg
</p>

<p align="center"><sub>
  <a href="LICENSE">MIT license</a> &nbsp; · &nbsp; <a href="https://github.com/viamindev/cgPilot/actions/workflows/check.yml">Tests</a> &nbsp; · &nbsp; <a href="docs/guide.md#tools-and-licenses">Tool licenses</a> &nbsp; · &nbsp; <a href="docs/guide.md#assets">Asset rights</a><br>
  AI services may cost extra. Check commercial use and redistribution rights for each asset.
</sub></p>
