<picture><source media="(max-width: 640px)" srcset="docs/images/readme/hero-mobile.svg"><img src="docs/images/readme/hero.svg" width="100%" alt="cgPilot — Claude, Codex, Blender, ArtCraft"></picture>

A [Codex](https://openai.com/codex/) and [Claude Code](https://claude.ai/) skill for [Blender](https://www.blender.org/) shot production, with independent reviews of framing, shading and motion.

[**Install**](#quick-start) &nbsp; / &nbsp; [Pipeline](#the-pipeline) &nbsp; / &nbsp; [Shot review](#built-with-cgpilot) &nbsp; / &nbsp; [Русский](README.ru.md)

<p><a href="https://raw.githubusercontent.com/viamindev/cgPilot/main/docs/images/alder-creek-breakdown.mp4"><img src="docs/images/alder-creek-final.webp" width="100%" alt="A black Impala turns toward Alder Creek Motel. Red taillights and amber windows reflect on wet asphalt."></a><br>
<sub><strong>Alder Creek Motel</strong> · Cycles + EffectCraft · <a href="https://raw.githubusercontent.com/viamindev/cgPilot/main/docs/images/alder-creek-breakdown.mp4">Breakdown 00:34</a></sub></p>

## The pipeline

<p align="center">
  <a href="https://raw.githubusercontent.com/viamindev/cgPilot/main/docs/images/alder-creek-breakdown.mp4"><img src="docs/images/alder-creek-breakdown.webp" width="100%" alt="Scene assembly, wireframe, car animation, depth, emission and wet road mask, followed by the finished shot."></a><br>
  <sub><strong>Alder Creek Motel</strong> &nbsp; · &nbsp; <a href="https://raw.githubusercontent.com/viamindev/cgPilot/main/docs/images/alder-creek-breakdown.mp4">Watch with sound · MP4 · 34 s</a></sub>
</p>

The Lead edits the Blender scene. Scout researches assets and rights. Two reviewers check the image and motion. The Gatekeeper audits four milestones.

<a href="docs/images/flow-en.svg"><picture><source media="(max-width: 760px)" srcset="docs/images/readme/pipeline-mobile.svg"><img src="docs/images/readme/pipeline.svg" width="100%" alt="Brief and Layout lead to Models. Lookdev runs alongside Rig and Animation. Finish waits for both branches, then Final review. See the review criteria below."></picture></a>

[**Full decision tree**](docs/images/flow-en.svg) · [Review criteria](docs/stages.md) · [Decision paths](#decision-paths)

**Direction** covers Brief and Layout. **Visual** covers Models and Lookdev. **Motion** covers Rig and Animation. **Delivery** covers Finish and Final review. Approve the brief and camera together at Layout, light and animation before the full render, then the finished piece at Final.

**What changes after a revision?** Reopening Lookdev for a shader fix invalidates completed Finish and Final review. Rig and Animation stay approved. Reopening Models affects both branches.

[Dependencies in code](skills/cgpilot/scripts/stage.py)

<details>
<summary><strong>Review criteria by stage</strong></summary>

| Stage | Review material |
| --- | --- |
| Brief | Scope, references and assumptions |
| Layout | Camera, proxies at scale, timing beats, a shot element list and a rough lit frame beside the reference |
| Models | Six fixed views and a wireframe per hero asset, the lit frame again, plus a crop per zone such as sky or ground |
| Lookdev | Separate material and lighting checks in the final renderer |
| Rig & animation | Pivots, travel limits, skin weights and contact through the full action |
| Finish & final review | Matched render and comp frames, then playback at delivery speed |

The whole frame, heroes, zones, light and materials need at least 7/10. Only the artist can accept less.

Each group gets one audit at its last active step. Skip optional steps with a reason. Keep the evidence and reviewer decisions for each active build step.

</details>

<details>
<summary><strong>Tools and references</strong></summary>

Build, light, animate and render each shot in **Blender**. Composite render passes, mask individual objects and grade the image in **EffectCraft**. Design and mix the sound in **SoundCraft**, then cut the sequence in **FilmCraft**.

**Layout through Finish require a reference check before work starts.** Before building, the Lead gathers what that stage needs: camera and staging frames, photos and dimensions of each hero, material and light photos, motion footage, a grade target and sound recordings. A reviewer confirms they hold before work begins, and the gate stays closed without that decision.

[Detailed flowchart](docs/images/flow-en.svg) · [Roles](docs/install.md#roles) · [Render handoff](skills/cgpilot/references/layout.md#render-and-compositing-handoff)

</details>

<details>
<summary><strong>Who checks the shot and how fixes work</strong></summary>

**Reviewer** judges how every stage looks: camera and staging, the whole shot before single models, light and materials in the final renderer, then render, comp and edit. The **Motion Reviewer** checks anything that bends, turns or moves. It covers people and animals down to an isolated hand, and mechanisms from a door hinge to steering and suspension. It always starts from **real reference**: footage of the same action, speed and load, or the real machine's specifications, checked against its own web research. Without reference that holds, motion stays open.

Return a `FIX` to its cause. Supply missing views for `NEEDS EVIDENCE`. After two rounds, carry repeated cosmetic `MINOR` notes forward and take remaining blockers to the artist. Independent work continues.

</details>

<details>
<summary><strong>Models and reasoning effort by role</strong></summary>

| Role | Codex | Claude Code |
| --- | --- | --- |
| <sub>Lead</sub> | GPT-6.3 Astra<br><sub>persistent</sub> | Opus 5.6<br><sub>medium or high</sub> |
| <sub>Scout</sub> | [Astra · medium](agents/cgpilot_scout.toml) | [Sonnet · medium](agents/cgpilot-scout.md) |
| <sub>Reviewer</sub> | [Astra · medium](agents/cgpilot_reviewer.toml) | [Opus 5.6 · medium](agents/cgpilot-reviewer.md) |
| <sub>Motion Reviewer</sub> | [Astra · high](agents/cgpilot_motion_reviewer.toml) | [Opus 5.6 · high](agents/cgpilot-motion-reviewer.md) |
| <sub>Gatekeeper</sub> | [Astra · medium](agents/cgpilot_gatekeeper.toml) | [Sonnet · medium](agents/cgpilot-gatekeeper.md) |

[Role names and commands](docs/install.md#roles) · [Model choices and fallbacks](skills/cgpilot/references/models.md)

</details>

<details>
<summary><strong>From source to close-up</strong></summary>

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

</details>

## Built with cgPilot

[Final frame](docs/images/alder-creek-final.webp) &nbsp; · &nbsp; Blender Cycles + EffectCraft

**Where did the reflection disappear?** Compare the same frame in the Cycles beauty and the final comp. If the reflection is present in the beauty, inspect the wet road mask and grade in EffectCraft. If it is missing, check roughness and lighting in Blender.

<details>
<summary><strong>Example revision request · SH010</strong></summary>

> **Revision request** · The taillight reflection disappears on the wet road. Compare the Cycles beauty and the comp at frame 108. If the reflection survives in the beauty, check the road matte and grade in EffectCraft. Otherwise, check roughness and lighting in Blender. Keep the approved camera and animation. Return a 1:1 crop and the full frame before and after the fix.

</details>

### Motion review · Steering contact

<p align="center">
  <a href="docs/images/alder-creek-steering.webp"><img src="docs/images/alder-creek-steering.webp" width="55.65%" alt="Driver’s view of both hands changing grip through a turn."></a>
  <a href="docs/images/alder-creek-framing.webp"><img src="docs/images/alder-creek-framing.webp" width="42.4%" alt="Side view of the hands and wheel. The orange outline shows the camera’s field of view."></a><br>
  <sub><strong>Driver’s view</strong> &nbsp; / &nbsp; <strong>Side view</strong> with camera framing</sub>
</p>

Check the grip transfer from both angles. The driver’s view shows when the fingers release. The side view exposes wrist rotation and fingertip sliding outside the camera frustum.

## Quick start

Windows, macOS or Linux, Python 3.11+ and [Blender connected via MCP](https://pypi.org/project/mcp-for-blender/). For gated production, use the [full setup](docs/install.md#full-setup-with-all-roles) or the Claude Code plugin. Choose one method per client.

<details>
<summary><strong>Windows · one PowerShell command</strong></summary>

With Python 3.11+, copy one line for your client. Includes all four roles. No Git or admin rights required.

**Codex**

```powershell
python -I -c "import hashlib,sys,tempfile,runpy,urllib.request as u; from pathlib import Path; b=u.urlopen('https://github.com/viamindev/cgPilot/releases/download/v0.6.1/cgpilot.pyz',timeout=30).read(); hashlib.sha256(b).hexdigest()=='73199e1d9b1682f445590c741ca52ec3ceb534c9cf0cc21fc25b39a8ea82aad3' or sys.exit('SHA-256 mismatch'); d=tempfile.TemporaryDirectory(); p=Path(d.name)/'cgpilot.pyz'; p.write_bytes(b); runpy.run_path(str(p),run_name='__main__'); d.cleanup()" codex
```

**Claude Code**

```powershell
python -I -c "import hashlib,sys,tempfile,runpy,urllib.request as u; from pathlib import Path; b=u.urlopen('https://github.com/viamindev/cgPilot/releases/download/v0.6.1/cgpilot.pyz',timeout=30).read(); hashlib.sha256(b).hexdigest()=='73199e1d9b1682f445590c741ca52ec3ceb534c9cf0cc21fc25b39a8ea82aad3' or sys.exit('SHA-256 mismatch'); d=tempfile.TemporaryDirectory(); p=Path(d.name)/'cgpilot.pyz'; p.write_bytes(b); runpy.run_path(str(p),run_name='__main__'); d.cleanup()" claude
```

Restart your session. [Setup, updates and Blender](docs/install.md#windows)

</details>

<details>
<summary><strong>Codex</strong></summary>

Run in a terminal.

```sh
codex plugin marketplace add viamindev/cgPilot
codex plugin add cgpilot@cgpilot
```

In a new session, type `$`, choose **cgpilot** and add your shot brief. The plugin installs the skill alone. For independent reviews, [add the four roles](docs/install.md#full-setup-with-all-roles).

</details>

<details>
<summary><strong>Claude Code</strong></summary>

Run in Claude Code 2.1.354 or later. This includes all four roles.

```text
/plugin install cgPilot --marketplace viamindev/cgPilot
```

Start a new session and enter `/cgPilot:cgpilot` followed by your shot brief.

</details>

## Decision paths

<details>
<summary><strong>Open the nine decision trees</strong></summary>

Follow the code at the end of each arrow. For example, a missing highlight at final review goes through **G1 → G3**. A shader issue returns to **D1**. A compositing issue returns to **H2**. Approved animation carries forward.

<details>
<summary><strong>A · Request, brief and camera</strong></summary>

<p align="center">
<picture>
  <source media="(max-width: 640px)" srcset="docs/images/routes/a-en-compact.svg">
  <img src="docs/images/routes/a-en.svg" width="100%" alt="A1 What do you need? A2 Where does the look come from? A3 Is the edit locked? A4 Brief ready? A5 Camera and proxies at scale A6 Frame and element list ready?">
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
  <img src="docs/images/routes/f-en.svg" width="100%" alt="F1 All planned evidence ready? F2 Who reviews the evidence? F3 Decision for each check? F4 Process audit complete? F5 Another round available? F6 After two rounds, what next? F7 Does this need artist approval? F8 Independent substitute available?">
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

</details>

## Roadmap

<details>
<summary><strong>Planned features and examples</strong></summary>

- **Simulations**: cloth, hair and fur, liquids, particles such as rain, snow and dust, smoke, fire and destruction, all with physically correct behavior. Each follows the same stages: real references first, then independent review.
- **Characters**: facial animation and lip sync to dialogue. Motion capture import, cleanup and retargeting, including capture from video.
- **VFX**: camera tracking and CG integrated into live-action footage. Photogrammetry and Gaussian splats for scanned assets.
- **Color and delivery**: ACES/OCIO and HDR, with delivery presets for YouTube, vertical 9:16 and cinema.
- **Rendering**: cloud and batch rendering of long sequences with time and cost estimates.
- **Sequences**: several shots with shared assets, continuity between shots, storyboards and animatics.
- **DaVinci Resolve**: working rules for editing, color grading and compositing.
- **Examples**: more sample projects in other genres, with video breakdowns.

</details>

## Documentation

[Installation](docs/install.md) · [Stages and gates](docs/stages.md) · [Production guide](docs/guide.md) · [Glossary](GLOSSARY.md) · [Contributing](CONTRIBUTING.md)

---

<p align="center">
  <strong>Free and open-source production tools</strong><br>
  Blender · <a href="https://getartcraft.dev/">ArtCraft</a> (EffectCraft · FilmCraft · SoundCraft) · Python · FFmpeg
</p>

<p align="center"><sub>
  <a href="LICENSE">MIT license</a> &nbsp; · &nbsp; <a href="https://github.com/viamindev/cgPilot/actions/workflows/check.yml">Tests</a> &nbsp; · &nbsp; <a href="docs/guide.md#tools-and-licenses">Tool licenses</a> &nbsp; · &nbsp; <a href="docs/guide.md#assets">Asset rights</a><br>
  AI services may cost extra. Check commercial use and redistribution rights for each asset.
</sub></p>

<p align="center">
  <a href="https://x.com/viamindev"><img src="docs/images/contact-x.svg" height="44" alt="X · @viamindev"></a> &nbsp;
  <a href="https://t.me/viaminds"><img src="docs/images/contact-telegram.svg" height="44" alt="Telegram · @viaminds"></a> &nbsp;
  <a href="mailto:mail@viamind.agency"><img src="docs/images/contact-email.svg" height="44" alt="mail@viamind.agency"></a>
</p>
