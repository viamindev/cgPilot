"""Install cgPilot and its four roles as regular files, without admin rights."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / "skills/cgpilot"


def install(client):
    codex = client == "codex"
    config = Path(os.environ.get("CODEX_HOME" if codex else "CLAUDE_CONFIG_DIR")
                  or Path.home() / ("." + client)).expanduser()
    skill = (Path.home() / ".agents" if codex else config) / "skills/cgpilot"
    roles = config / "agents"
    sources = {skill / p.relative_to(SKILL): p for p in SKILL.rglob("*")
               if p.is_file() and p.suffix in {".md", ".py", ".txt", ".yaml", ".toml"}
               and "__pycache__" not in p.parts}
    profiles = list((ROOT / "agents").glob("cgpilot_*.toml" if codex else "cgpilot-*.md"))
    if len(profiles) != 4 or skill / "SKILL.md" not in sources:
        raise SystemExit("Incomplete checkout.")
    sources.update({roles / p.name: p for p in profiles})
    receipt = config / "cgpilot-install.json"
    if receipt.is_symlink() or skill.is_symlink() or roles.is_symlink():
        raise SystemExit("Linked installation detected. Keep one installation method.")
    previous = json.loads(receipt.read_text(encoding="utf-8")) if receipt.exists() else {}
    conflicts = [roles / "cgpilot" / p.name for p in profiles]
    if codex:
        conflicts.append(config / "skills/cgpilot")
    if not previous:
        conflicts.append(skill)
    for path in conflicts:
        if path.exists() or path.is_symlink():
            raise SystemExit(f"Existing installation at {path}. Review before installing.")

    pending = {}
    hashes = {}
    for dest, src in sources.items():
        key = src.relative_to(ROOT).as_posix()
        data = src.read_bytes()
        hashes[key] = hashlib.sha256(data).hexdigest()
        if dest.is_symlink() or any(parent.is_symlink() for parent in dest.parents if parent.is_relative_to(skill)):
            raise SystemExit(f"Linked destination: {dest}")
        if dest.exists():
            current = hashlib.sha256(dest.read_bytes()).hexdigest()
            if key not in previous or current not in (previous[key], hashes[key]):
                raise SystemExit(f"Preserving local file: {dest}. Reconcile before updating.")
            if current == hashes[key]:
                continue
        pending[dest] = data

    pending[receipt] = json.dumps(hashes, indent=2).encode()
    for dest, data in pending.items():
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            staged = Path(tmp) / "new"
            staged.write_bytes(data)
            staged.replace(dest)
    print(f"{client}: {skill} + four roles in {roles}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", choices=("codex", "claude"))
    install(parser.parse_args().client)
