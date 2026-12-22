# Install cgPilot

[README](../README.md) · [Roles](#roles) · [Claude Code quick start](#quick-start-in-claude-code) · [Codex quick start](#quick-start-in-codex) · [Full setup](#full-setup-with-all-roles) · [Update](#update) · [Stages](stages.md)

Requires [Windows](#windows), macOS or Linux, Python 3.11+ and a Blender MCP connection for 3D work. [ArtCraft](https://getartcraft.dev/apps) apps handle comp, edit and sound. FFmpeg with libx264 and ffprobe encodes previews. [GitHub CLI](https://cli.github.com/) is needed only for optional journal sync.

## Windows

Open PowerShell with [Python 3.11+](https://www.python.org/downloads/windows/) in the same account as Blender. Copy **one** command. If you use the Python launcher, replace `python` with `py -3`. Choose one installation method per client.

**Codex**

```powershell
python -I -c "import hashlib,sys,tempfile,runpy,urllib.request as u; from pathlib import Path; b=u.urlopen('https://github.com/viamindev/cgPilot/releases/download/v0.6.1/cgpilot.pyz',timeout=30).read(); hashlib.sha256(b).hexdigest()=='73199e1d9b1682f445590c741ca52ec3ceb534c9cf0cc21fc25b39a8ea82aad3' or sys.exit('SHA-256 mismatch'); d=tempfile.TemporaryDirectory(); p=Path(d.name)/'cgpilot.pyz'; p.write_bytes(b); runpy.run_path(str(p),run_name='__main__'); d.cleanup()" codex
```

**Claude Code**

```powershell
python -I -c "import hashlib,sys,tempfile,runpy,urllib.request as u; from pathlib import Path; b=u.urlopen('https://github.com/viamindev/cgPilot/releases/download/v0.6.1/cgpilot.pyz',timeout=30).read(); hashlib.sha256(b).hexdigest()=='73199e1d9b1682f445590c741ca52ec3ceb534c9cf0cc21fc25b39a8ea82aad3' or sys.exit('SHA-256 mismatch'); d=tempfile.TemporaryDirectory(); p=Path(d.name)/'cgpilot.pyz'; p.write_bytes(b); runpy.run_path(str(p),run_name='__main__'); d.cleanup()" claude
```

The command downloads the release installer, checks SHA-256 and installs the skill and all four roles for your user. No Git, elevation or policy change required. Start a new session and check `$cgpilot` in Codex or `/cgpilot` in Claude Code and the [four roles](#roles). Connect Blender separately.

To update, copy the new release's command. Keep `cgpilot-install.json` in the client configuration folder. Reconcile conflicting edits before retrying. For offline installation, verify the release asset against the hash above and run `python -I cgpilot.pyz codex` or `python -I cgpilot.pyz claude`. From a checkout use `python install.py codex` or `python install.py claude`.

### Windows project and Blender

Try a new project in an unused local directory. For Claude Code, change `.agents` to `.claude` or use your configured skill directory.

```powershell
$env:PYTHONUTF8 = '1'
$Root = Join-Path $HOME 'Projects\First shot'
$Scripts = Join-Path $HOME '.agents\skills\cgpilot\scripts'
python "$Scripts\project.py" init "$Root"
python "$Scripts\project.py" shot "$Root" SH010 --include Renders Comp Cache
python "$Scripts\stage.py" init "$Root"
python "$Scripts\stage.py" status "$Root"
```

Connect [MCP for Blender](https://pypi.org/project/mcp-for-blender/) in your client and enable its add-on in Blender. With the add-on listening, run `python "$Scripts\blender_batch.py" ping`. Launch checks `BLENDER_BIN`, then PATH, then the newest numbered Blender installation under Program Files. To select a portable build, set `$env:BLENDER_BIN` to the full path of `blender.exe` before launch.

For previews, check `Get-Command ffmpeg, ffprobe` and libx264 support. Check each [Craft connection](../skills/cgpilot/references/craft.md#mcp-connection) separately. The offline suite uses a simulated Blender connection. Live app integration and GPU rendering need a local check.

## Roles

| Role | Codex | Claude Code |
| --- | --- | --- |
| Lead | `$cgpilot` · GPT-6.3 Astra with `persistent` effort (recommended) | `/cgpilot` · Opus 5.6, medium or high |
| [Look review](../skills/cgpilot/references/team.md#independent-review) | `cgpilot_reviewer` · Astra, medium | `cgpilot-reviewer` · Opus 5.6, medium |
| [Motion review](../skills/cgpilot/references/team.md#motion-review) | `cgpilot_motion_reviewer` · Astra, high | `cgpilot-motion-reviewer` · Opus 5.6, high |
| [Research and assets](../skills/cgpilot/references/team.md#sourcing-assignment) | `cgpilot_scout` · Astra, medium | `cgpilot-scout` · Sonnet, medium |
| [Stage gate audit](../skills/cgpilot/references/team.md#gatekeeper) | `cgpilot_gatekeeper` · Astra, medium | `cgpilot-gatekeeper` · Sonnet, medium |

The lead edits. The other roles read evidence and report. Choose one install method per client. See the [model guide](../skills/cgpilot/references/models.md) for session commands, task-specific settings and provider differences. No global model settings are changed.

## Quick start in Claude Code

Install the skill and all four roles from the plugin marketplace. This needs Claude Code 2.1.354 or later.

```text
/plugin install cgPilot --marketplace viamindev/cgPilot
```

Start a new session and type `/cgPilot:cgpilot` with your brief. The roles are `cgPilot:cgpilot-reviewer`, `cgPilot:cgpilot-motion-reviewer`, `cgPilot:cgpilot-gatekeeper` and `cgPilot:cgpilot-scout`. Update with `claude plugin update cgPilot@cgpilot`. Keep one Claude Code install method: the plugin next to linked roles lists each role twice.

### Blender in Claude Code

Run Claude Code on the machine that runs Blender, in the terminal, the desktop app or a Remote Control session, from the project folder. The local session also searches the web for references and assets. Keep cloud sessions for optional long research, planning and review. A cloud session reaches Blender through a relay, adds a network round trip to every call and copies every render before anyone can see it. Add the [MCP for Blender](https://pypi.org/project/mcp-for-blender/) server to the project's `.mcp.json`:

```json
{
  "mcpServers": {
    "blender": { "command": "uvx", "args": ["mcp-for-blender"] }
  }
}
```

Keep the addon current with `get_addon_status(update=True)` and leave its auto-start preference on, so Blender serves MCP as soon as it opens a file. Then the lead can open the scene itself with `python3 scripts/blender_batch.py launch <file.blend>` and run each edit, snapshot and reference compare in [one shell call](../skills/cgpilot/references/blender.md#fast-loop).

## Quick start in Codex

Paste this into Codex with the [skill installer](https://learn.chatgpt.com/docs/build-skills) available. This installs the skill alone: planning, critique and solo production. [Stage gates](stages.md) need the Reviewer and Gatekeeper roles, so use the [full setup](#full-setup-with-all-roles) for production.

```text
$skill-installer install https://github.com/viamindev/cgPilot/tree/main/skills/cgpilot
```

### Codex plugin

Use the pinned commands once the release tag exists. Until then use the local checkout. The repository is also a Codex plugin marketplace. The plugin installs the same skill, listed as `cgpilot:cgpilot`. Plugins carry no agent roles, so add the role links from the [full setup](#full-setup-with-all-roles) for stage gates.

```sh
codex plugin marketplace add viamindev/cgPilot@v0.6.1
codex plugin add cgpilot@cgpilot
```

Use `viamindev/cgPilot` without a tag to follow `main`, and `codex plugin marketplace upgrade cgpilot` to refresh it. Keep one Codex install method: a plugin next to a linked skill lists cgPilot twice.

## Full setup with all roles

Clone once on macOS or Linux. Review the files, then use the sections for your clients. These commands assume fresh installs and default home paths. If a target already exists, preserve local edits and reconcile the existing installation first.

```sh
git clone https://github.com/viamindev/cgPilot.git "$HOME/developer/cgPilot"
```

**Codex** uses a [skill](https://learn.chatgpt.com/docs/build-skills) and four [custom agents](https://learn.chatgpt.com/docs/agent-configuration/subagents).

```sh
(
  set -e
  cd "$HOME/developer/cgPilot"
  skill="$HOME/.agents/skills/cgpilot"
  scout="$HOME/.codex/agents/cgpilot/cgpilot_scout.toml"
  reviewer="$HOME/.codex/agents/cgpilot/cgpilot_reviewer.toml"
  motion="$HOME/.codex/agents/cgpilot/cgpilot_motion_reviewer.toml"
  gatekeeper="$HOME/.codex/agents/cgpilot/cgpilot_gatekeeper.toml"
  for path in "$skill" "$HOME/.codex/skills/cgpilot" "$scout" "$reviewer" "$motion" "$gatekeeper" \
      "$HOME/.codex/agents/cgpilot_scout.toml" "$HOME/.codex/agents/cgpilot_reviewer.toml" \
      "$HOME/.codex/agents/cgpilot_motion_reviewer.toml"
  do
    if [ -e "$path" ] || [ -L "$path" ]; then
      echo "Already installed at $path. Review your existing installation first."
      exit 1
    fi
  done
  mkdir -p "$HOME/.agents/skills" "$HOME/.codex/agents/cgpilot"
  ln -s "$PWD/skills/cgpilot" "$skill"
  ln -s "$PWD/agents/cgpilot_scout.toml" "$scout"
  ln -s "$PWD/agents/cgpilot_reviewer.toml" "$reviewer"
  ln -s "$PWD/agents/cgpilot_motion_reviewer.toml" "$motion"
  ln -s "$PWD/agents/cgpilot_gatekeeper.toml" "$gatekeeper"
)
```

**Claude Code** reads the same [skill](https://code.claude.com/docs/en/skills) with Markdown [subagents](https://code.claude.com/docs/en/sub-agents).

```sh
(
  set -e
  cd "$HOME/developer/cgPilot"
  skill="$HOME/.claude/skills/cgpilot"
  scout="$HOME/.claude/agents/cgpilot-scout.md"
  reviewer="$HOME/.claude/agents/cgpilot-reviewer.md"
  motion="$HOME/.claude/agents/cgpilot-motion-reviewer.md"
  gatekeeper="$HOME/.claude/agents/cgpilot-gatekeeper.md"
  for path in "$skill" "$scout" "$reviewer" "$motion" "$gatekeeper"
  do
    if [ -e "$path" ] || [ -L "$path" ]; then
      echo "Already installed at $path. Review your existing installation first."
      exit 1
    fi
  done
  mkdir -p "$HOME/.claude/skills" "$HOME/.claude/agents"
  ln -s "$PWD/skills/cgpilot" "$skill"
  ln -s "$PWD/agents/cgpilot-scout.md" "$scout"
  ln -s "$PWD/agents/cgpilot-reviewer.md" "$reviewer"
  ln -s "$PWD/agents/cgpilot-motion-reviewer.md" "$motion"
  ln -s "$PWD/agents/cgpilot-gatekeeper.md" "$gatekeeper"
)
```

For an existing checkout, add only missing role links using the paths above. Where the host requires regular files, copy the corresponding profile and refresh the copy after updates.

To try cgPilot for one Claude Code session without personal links, use `claude --plugin-dir "$HOME/developer/cgPilot"`. The [plugin name](https://code.claude.com/docs/en/plugins/manifest-reference) comes from the folder. With this checkout, use `/cgPilot:cgpilot`, `cgPilot:cgpilot-reviewer`, `cgPilot:cgpilot-motion-reviewer`, `cgPilot:cgpilot-gatekeeper` and `cgPilot:cgpilot-scout`.

## Update

Start a fresh session after installing. The Anatomy Reviewer is now the Motion Reviewer and also covers mechanisms. If you linked `cgpilot_anatomy_reviewer.toml` or `cgpilot-anatomy-reviewer.md`, remove those links and add the Motion Reviewer links above. Both linked installations read from the same checkout. Review incoming changes and update with `git pull --ff-only`. To pin a release in a clean checkout, use `git switch --detach v0.6.1`. In Codex, install `https://github.com/viamindev/cgPilot/tree/v0.6.1/skills/cgpilot`. Switch back with `git switch main`. `stage.py status` warns when a project was started with an incompatible version. Projects started with 0.5 keep their files. After `stage.py upgrade`, replan an open Rig with `--hero`, and Finish needs `stage.py approve` before it closes. Projects started with 0.6.0 continue as they are: rounds already planned keep their rules, and each new `plan` adds the look frame, zones and the 7/10 floor. Models and Lookdev then need `--zone` or `--no-zones`. The Claude Code Reviewer and Motion Reviewer run on Opus 5.6.
