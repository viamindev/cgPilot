<h1 align="center">cgPilot</h1>

<p align="center">
  <strong>Staged CG production for Codex and Claude Code</strong><br>
  From brief to final frame in Blender and ArtCraft. Independent reviewers close every stage.
</p>

<p align="center">
  <a href="https://github.com/viamindev/cgPilot/actions/workflows/check.yml"><img src="https://github.com/viamindev/cgPilot/actions/workflows/check.yml/badge.svg" alt="Check cgPilot"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#install"><strong>Install</strong></a> &nbsp; · &nbsp;
  <a href="#how-it-works">How it works</a> &nbsp; · &nbsp;
  <a href="docs/stages.md">Stages</a> &nbsp; · &nbsp;
  <a href="docs/guide.md">Production guide</a> &nbsp; · &nbsp;
  <a href="CONTRIBUTING.md">Contribute</a>
</p>

## Alder Creek Motel

<p align="center">
  <a href="docs/images/alder-creek-breakdown.gif"><img src="docs/images/alder-creek-breakdown.gif" width="100%" alt="Alder Creek Motel takes shape as a car pulls in. The shot shifts from wireframe to shading and color grading."></a><br>
  <sub><strong>Shot breakdown</strong> &nbsp; · &nbsp; Layout, models, rig, animation, lookdev and finish</sub>
</p>

**Scene assets** · Cars, a pickup, firs, shrubs, grass, roadside props and PBR maps for asphalt, wood and roof tiles.

### Hand animation

<p align="center">
  <a href="docs/images/alder-creek-steering.gif"><img src="docs/images/alder-creek-steering.gif" width="55.65%" alt="Driver’s POV. The hands cross to turn the wheel and change grips as the car straightens."></a>
  <a href="docs/images/alder-creek-framing.gif"><img src="docs/images/alder-creek-framing.gif" width="42.4%" alt="Side view. The orange lines show the camera’s field of view and the arrow shows its direction."></a><br>
  <sub><strong>Driver’s POV</strong> &nbsp; · &nbsp; <strong>Side view</strong> with camera framing</sub>
</p>

**Anatomy** · We checked wrist limits and fingertip contact with the rim throughout the turn.<br>
**Weight and inertia** · One hand takes the load while the other releases, swings around and settles back on the rim.

### Final frame

<p align="center">
  <a href="docs/images/alder-creek-final.webp"><img src="docs/images/alder-creek-final.webp" width="100%" alt="A black Impala turns toward the motel. Red neon and warm window light reflect on the rain-soaked road."></a><br>
  <sub><strong>Render</strong> &nbsp; Blender Cycles &nbsp; · &nbsp; <strong>Color</strong> &nbsp; EffectCraft</sub>
</p>

## How it works

```text
Brief → Layout → Models ─┬→ Lookdev ──────────────┐
                         └→ Rig → Animation → Finish → Final review
```

- **One lead edits.** The lead works in Blender and ArtCraft through MCP, one stage at a time. `stage.py` shows a stage's steps only after the earlier gates have passed.
- **Fixed evidence.** Each gate names the views it needs in advance: shot-camera frames, six angles and a wireframe per hero model, final-renderer beauties, playback at delivery speed.
- **Independent review.** Read-only reviewers judge the evidence before they see the build list and answer KEEP, FIX or NEEDS EVIDENCE. People and animals go to a dedicated anatomy reviewer.
- **Audited gates.** A Gatekeeper checks that the process was followed. A stage closes only with every check KEEP and a PASS verdict. Failures return to the stage that owns the cause.

[Stages, roles and a worked gate →](docs/stages.md)

## Install

<details>
<summary><strong>Codex</strong> · Install the skill</summary>

Paste into Codex with the [skill installer](https://learn.chatgpt.com/docs/build-skills) available.

```text
$skill-installer install https://github.com/viamindev/cgPilot/tree/main/skills/cgpilot
```

Open a new session and type `$cgpilot`, followed by your brief. This installs the skill alone, enough for planning and critique. Production gates need the reviewer roles from the [full setup](docs/install.md#full-setup-with-all-roles).

</details>

<details>
<summary><strong>Claude Code</strong> · Try one session</summary>

Run on macOS or Linux. Skip the clone if you already have this checkout.

```sh
git clone https://github.com/viamindev/cgPilot.git "$HOME/developer/cgPilot"
claude --plugin-dir "$HOME/developer/cgPilot"
```

Type `/cgPilot:cgpilot`, followed by your brief.

</details>

[Full setup with all roles →](docs/install.md#full-setup-with-all-roles) · [Requirements →](docs/install.md)

---

**Free and open-source production tools** &nbsp; Blender · EffectCraft · FilmCraft · SoundCraft<br>
<sub>AI services may cost extra. Check <a href="docs/guide.md#tools-and-licenses">tool licenses</a> and <a href="docs/guide.md#assets">asset rights</a> before delivery.</sub>
