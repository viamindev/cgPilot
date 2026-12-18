<h1 align="center">cgPilot</h1>

<p align="center">
  <strong>A full CG pipeline for AI agents. Studio discipline, every stage reviewed.</strong><br>
  From the first brief to the final frame in Blender and ArtCraft, with Codex or Claude Code as your lead artist.
</p>

<p align="center">
  <a href="https://github.com/viamindev/cgPilot/actions/workflows/check.yml"><img src="https://github.com/viamindev/cgPilot/actions/workflows/check.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/Codex-ready-111111?logo=openai&logoColor=white" alt="Codex">
  <img src="https://img.shields.io/badge/Claude_Code-ready-d97757?logo=claude&logoColor=white" alt="Claude Code">
  <img src="https://img.shields.io/badge/Blender-MCP-e87d0d?logo=blender&logoColor=white" alt="Blender MCP">
</p>

<p align="center">
  <strong>English</strong> &nbsp;·&nbsp; <a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <a href="#quick-start"><strong>Quick start</strong></a> &nbsp;·&nbsp;
  <a href="#the-pipeline">Pipeline</a> &nbsp;·&nbsp;
  <a href="#the-team">Team</a> &nbsp;·&nbsp;
  <a href="#built-with-cgpilot">Showcase</a> &nbsp;·&nbsp;
  <a href="#documentation">Docs</a>
</p>

<p align="center">
  <a href="docs/images/alder-creek-breakdown.webp"><img src="docs/images/alder-creek-breakdown.webp" width="100%" alt="Alder Creek Motel takes shape as a car pulls in. The shot moves from wireframe to shading and color grading."></a><br>
  <sub><strong>Alder Creek Motel</strong> &nbsp;·&nbsp; layout → models → rig → animation → lookdev → finish, one shot built with cgPilot</sub>
</p>

## Why cgPilot

<table>
  <tr>
    <td width="33%" valign="top">
      <h3>🎬 Full pipeline</h3>
      Brief, layout, modeling, lookdev, rigging, animation, render, comp, edit and sound. One skill covers the whole shot, not a single step of it.
    </td>
    <td width="33%" valign="top">
      <h3>🔒 Nothing ships unchecked</h3>
      Every stage closes on fixed evidence, a blind independent review and a Gatekeeper audit. `stage.py` refuses to skip ahead, and the lead never signs off its own work.
    </td>
    <td width="33%" valign="top">
      <h3>🦴 Anatomy that holds up</h3>
      A dedicated reviewer checks joints, skin weights, grips and weight transfer through every frame, down to a single hand on a steering wheel.
    </td>
  </tr>
  <tr>
    <td valign="top">
      <h3>🔁 Fixes go to the cause</h3>
      A defect found late returns to the stage that caused it. Only the work that depends on it is redone.
    </td>
    <td valign="top">
      <h3>🆓 Free, open toolchain</h3>
      Blender, EffectCraft, FilmCraft and SoundCraft by default. Free assets from your library, Fab, Quixel and Poly Haven, with rights tracked per asset.
    </td>
    <td valign="top">
      <h3>💾 Picks up where you left off</h3>
      Stage state, evidence and reviews live in the project folder. A new session continues the same production.
    </td>
  </tr>
</table>

## The pipeline

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/pipeline-en-dark.svg">
  <img src="docs/images/pipeline-en-light.svg" width="100%" alt="cgPilot stages: Brief, Layout, Models, then Lookdev and Rig in parallel, Animation, Finish and Final review. A gate sits between every stage, and failed checks return to the stage that owns the cause.">
</picture>

Each stage opens only after the previous gate passes. At every gate:

1. **Evidence is fixed in advance.** Shot-camera frames, six angles and a wireframe per hero model, final-renderer beauties, playback at delivery speed. No cherry-picked views.
2. **Reviewers look blind.** They judge the frame before they see the build list and answer `KEEP`, `FIX` or `NEEDS EVIDENCE`.
3. **The Gatekeeper audits the process.** Every file present, the right reviewers, earlier findings rechecked, nothing from a later stage.
4. **`stage.py` closes the stage.** It refuses until all of the above is on disk. After three failed rounds, you decide.

[How stages and gates work, with a worked example →](docs/stages.md)

## The team

One lead builds. Four read-only specialists check the work and never touch the scene. Each role runs at its own model and reasoning effort: high where a miss is expensive, lower where the check is a checklist.

| Role | What it does | Codex | Claude Code |
| --- | --- | --- | --- |
| **Lead** | Interviews you, builds in Blender and ArtCraft, captures evidence, runs the stages | `$cgpilot`<br><sub>GPT-6.3 Astra · persistent</sub> | `/cgpilot`<br><sub>Opus · medium or high</sub> |
| **Reviewer** | Judges composition, models, light and materials from the evidence | `cgpilot_reviewer`<br><sub>Astra · medium</sub> | `cgpilot-reviewer`<br><sub>Opus · medium</sub> |
| **Anatomy Reviewer** | Checks bodies and limbs: joints, skin weights, contact, weight transfer | `cgpilot_anatomy_reviewer`<br><sub>Astra · high</sub> | `cgpilot-anatomy-reviewer`<br><sub>Opus · high</sub> |
| **Gatekeeper** | Audits each gate and returns PASS or BLOCK | `cgpilot_gatekeeper`<br><sub>Astra · medium</sub> | `cgpilot-gatekeeper`<br><sub>Sonnet · medium</sub> |
| **Scout** | Finds look and motion references and free assets, and checks their rights | `cgpilot_scout`<br><sub>Astra · medium</sub> | `cgpilot-scout`<br><sub>Sonnet · medium</sub> |

Settings live in each profile in [`agents/`](agents) and can be changed there. The [model guide](skills/cgpilot/references/models.md) covers session commands and when to raise effort.

## Built with cgPilot

<p align="center">
  <a href="docs/images/alder-creek-steering.webp"><img src="docs/images/alder-creek-steering.webp" width="55.65%" alt="Driver’s POV. The hands cross to turn the wheel and change grips as the car straightens."></a>
  <a href="docs/images/alder-creek-framing.webp"><img src="docs/images/alder-creek-framing.webp" width="42.4%" alt="Side view. The orange lines show the camera’s field of view and the arrow shows its direction."></a><br>
  <sub><strong>Hand animation</strong> &nbsp;·&nbsp; driver’s POV and side view with camera framing</sub>
</p>

- **Anatomy** · Wrist limits and fingertip contact with the rim are checked through the whole turn.
- **Weight and inertia** · One hand takes the load while the other releases, swings around and settles back on the rim.
- **Scene assets** · Cars, a pickup, firs, shrubs, grass, roadside props and PBR maps for asphalt, wood and roof tiles.

<p align="center">
  <a href="docs/images/alder-creek-final.webp"><img src="docs/images/alder-creek-final.webp" width="100%" alt="A black Impala turns toward the motel. Red neon and warm window light reflect on the rain-soaked road."></a><br>
  <sub><strong>Final frame</strong> &nbsp;·&nbsp; rendered in Blender Cycles, graded in EffectCraft</sub>
</p>

## Quick start

<details open>
<summary><strong>Claude Code</strong> · one session, all roles</summary>

Run on macOS or Linux.

```sh
git clone https://github.com/viamindev/cgPilot.git "$HOME/developer/cgPilot"
claude --plugin-dir "$HOME/developer/cgPilot"
```

Type `/cgPilot:cgpilot` followed by your brief.

</details>

<details>
<summary><strong>Codex</strong> · skill only, for planning and critique</summary>

Paste into Codex with the [skill installer](https://learn.chatgpt.com/docs/build-skills) available, then open a new session and type `$cgpilot` with your brief.

```text
$skill-installer install https://github.com/viamindev/cgPilot/tree/main/skills/cgpilot
```

Stage gates need the reviewer roles. For production, use the [full setup](docs/install.md#full-setup-with-all-roles).

</details>

**Your first brief**

```text
$cgpilot A black sedan turns into a roadside motel at night in the rain.
One six-second shot, 16:9, delivered as a graded 4K render.
```

**Bring references if you can.** A photo, a film frame or a sketch pins down camera, light and materials far better than words. cgPilot opens by asking how you want to start: from references, from text with references found for you, or from text alone.

cgPilot interviews you until the brief is clear, waits for your approval, then blocks the camera in Layout before any final modeling. You approve the brief, the camera and the delivery. Everything in between is built, reviewed and fixed stage by stage.

Write in any language. cgPilot keeps briefs, decisions and lessons in English.

Requires Python 3.11+ and a [Blender MCP](docs/install.md) connection for 3D. [Full setup with all roles →](docs/install.md#full-setup-with-all-roles)

## Documentation

| | |
| --- | --- |
| [Install](docs/install.md) | Requirements, roles, full setup for both clients, updates |
| [Stages and gates](docs/stages.md) | The eight stages, the gate loop, what each stage uses, a worked example |
| [Production guide](docs/guide.md) | Project layout, privacy and journal sync, assets, tool licenses |
| [A street at blue hour](docs/street-at-dusk.md) | A planning session from brief to recommended camera |
| [Glossary](GLOSSARY.md) | Stage, gate, hero, KEEP, FIX and the rest |
| [Contributing](CONTRIBUTING.md) | Reporting problems, changing the skill, running the checks |

---

<p align="center">
  <strong>Free and open-source toolchain</strong> &nbsp; Blender · EffectCraft · FilmCraft · SoundCraft · Python · FFmpeg<br>
  <sub>cgPilot is MIT licensed. AI services may cost extra. Check <a href="docs/guide.md#tools-and-licenses">tool licenses</a> and <a href="docs/guide.md#assets">asset rights</a> before delivery.</sub>
</p>
