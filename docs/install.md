# Install cgPilot

[README](../README.md) · [Roles](#roles) · [Claude Code quick start](#quick-start-in-claude-code) · [Codex quick start](#quick-start-in-codex) · [Full setup](#full-setup-with-all-roles) · [Update](#update) · [Stages](stages.md)

Requires macOS or Linux, Python 3.11+ and a Blender MCP connection for 3D work. [ArtCraft](https://getartcraft.dev/apps) apps handle comp, edit and sound. FFmpeg with libx264 and ffprobe encodes previews. [GitHub CLI](https://cli.github.com/) is needed only for optional journal sync.

## Roles

| Role | Codex | Claude Code |
| --- | --- | --- |
| Lead | `$cgpilot` · GPT-6.3 Astra with `persistent` effort (recommended) | `/cgpilot` · Opus, medium or high |
| [Look review](../skills/cgpilot/references/team.md#independent-review) | `cgpilot_reviewer` · Astra, medium | `cgpilot-reviewer` · Opus, medium |
| [Motion review](../skills/cgpilot/references/team.md#motion-review) | `cgpilot_motion_reviewer` · Astra, high | `cgpilot-motion-reviewer` · Opus, high |
| [Research and assets](../skills/cgpilot/references/team.md#sourcing-assignment) | `cgpilot_scout` · Astra, medium | `cgpilot-scout` · Sonnet, medium |
| [Stage gate audit](../skills/cgpilot/references/team.md#gatekeeper) | `cgpilot_gatekeeper` · Astra, medium | `cgpilot-gatekeeper` · Sonnet, medium |

The lead edits. The other roles read evidence and report. Choose one install method per client. See the [model guide](../skills/cgpilot/references/models.md) for session commands, task-specific settings and provider differences. No global model settings are changed.

## Quick start in Claude Code

Install the skill and all four roles from the plugin marketplace. This needs Claude Code 2.1.275 or later.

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

The repository is also a Codex plugin marketplace. The plugin installs the same skill, listed as `cgpilot:cgpilot`. Plugins carry no agent roles, so add the role links from the [full setup](#full-setup-with-all-roles) for stage gates.

```sh
codex plugin marketplace add viamindev/cgPilot@v0.3.4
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

Start a fresh session after installing. The Anatomy Reviewer is now the Motion Reviewer and also covers mechanisms. If you linked `cgpilot_anatomy_reviewer.toml` or `cgpilot-anatomy-reviewer.md`, remove those links and add the Motion Reviewer links above. Both linked installations read from the same checkout. Review incoming changes and update with `git pull --ff-only`. To pin a release in a clean checkout, use `git switch --detach v0.3.4`. In Codex, install `https://github.com/viamindev/cgPilot/tree/v0.3.4/skills/cgpilot`. Switch back with `git switch main`. `stage.py status` warns when a project was started with an incompatible version.
