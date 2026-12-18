<h1 align="center">cgPilot</h1>

<p align="center">
  <strong>A CG skill for Codex and Claude Code</strong><br>
  Plan shots, build 3D scenes, review motion and carry sound across cuts.
</p>

<p align="center">
  <a href="#install"><strong>Install</strong></a> &nbsp; · &nbsp;
  <a href="docs/guide.md">Production guide</a> &nbsp; · &nbsp;
  <a href="docs/guide.md#agents">Agents</a> &nbsp; · &nbsp;
  <a href="LICENSE">MIT</a>
</p>

## Alder Creek · Breakdown

![Alder Creek Motel takes shape as a car pulls in. The shot shifts from wireframe to shading and color grading.](docs/images/alder-creek-breakdown.gif)

**Final frame** · Blender Cycles + EffectCraft

[![A black Impala turns toward the motel. Red neon and warm window light reflect on the rain-soaked road.](docs/images/alder-creek-final.webp)](docs/images/alder-creek-final.webp)

**Scene assets** · Cars and a pickup, fir trees, shrubs, grass, roadside props and PBR textures for asphalt, wood and roof tiles.

## Hand animation

**Driver’s POV**

<p><img src="docs/images/alder-creek-steering.gif" width="100%" alt="From the driver’s seat, the hands cross over to turn the wheel, then change grips again as the car straightens."></p>

**Side view** · The orange lines show the camera’s field of view. The arrow shows where it points.

<p><img src="docs/images/alder-creek-framing.gif" width="100%" alt="A side view isolates the driver's hands, forearms and steering wheel. The moving camera frame shows when each hand leaves the shot."></p>

**Anatomy** · We checked wrist limits and fingertip contact with the rim throughout the turn.<br>
**Weight and inertia** · Watch how one hand takes the load while the other releases, swings around and settles into a new grip.

## Install

<details>
<summary><strong>Codex</strong> · Install the skill</summary>

Paste into Codex with the [skill installer](https://learn.chatgpt.com/docs/build-skills) available.

```text
$skill-installer install https://github.com/viamindev/cgPilot/tree/main/skills/cgpilot
```

Open a new session and type `$cgpilot`, followed by your brief.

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

[Full setup with Scout and both reviewers →](docs/guide.md#install)

---

**Free and open-source production tools** &nbsp; Blender · EffectCraft · FilmCraft · SoundCraft<br>
<sub>AI services may cost extra. Check <a href="docs/guide.md#tools-and-licenses">tool licenses</a> and <a href="docs/guide.md#assets">asset rights</a> before delivery.</sub>
