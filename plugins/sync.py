"""Refresh the Codex plugin copy of the skill and both plugin versions.

Codex copies a plugin into its cache without following links, so the plugin
holds a real copy of skills/cgpilot. Run after changing the skill:

    python3 plugins/sync.py
"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills" / "cgpilot"
PLUGIN = ROOT / "plugins" / "cgpilot"
COPY = PLUGIN / "skills" / "cgpilot"
MANIFEST = PLUGIN / ".codex-plugin" / "plugin.json"
CLAUDE_MARKET = ROOT / ".claude-plugin" / "marketplace.json"
SKIP = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")


def skill_version():
    header = (SOURCE / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
    return re.search(r'^\s+version:\s*"?([^"\s]+)"?\s*$', header, re.M).group(1)


def main():
    if COPY.exists():
        shutil.rmtree(COPY)
    shutil.copytree(SOURCE, COPY, ignore=SKIP)
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    manifest["version"] = skill_version()
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    market = json.loads(CLAUDE_MARKET.read_text(encoding="utf-8"))
    for entry in market["plugins"]:
        entry["version"] = manifest["version"]
    CLAUDE_MARKET.write_text(json.dumps(market, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Plugin copy refreshed at version {manifest['version']}.")


if __name__ == "__main__":
    main()
