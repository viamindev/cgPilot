"""Dev-only token guard for the entry point and focused lookups."""
from pathlib import Path
import subprocess
import sys

import tiktoken

SKILL = Path(__file__).resolve().parents[1] / "skills/cgpilot"
ENC = tiktoken.get_encoding("o200k_base")
# v0.4.0 entry point + whole matching references, counted separately.
CASES = {
    # Local pre-split entry + production#walking.
    "walking": (1301, "motion/locomotion#walking"),
    "inertia": (3235, "production#weight-and-inertia team#motion-review"),
    "model review": (2610, "review#independent-model-review team#independent-review"),
    "comp handoff": (1752, "rendering#passes craft#effectcraft"),
}


def measure():
    entry = len(ENC.encode((SKILL / "SKILL.md").read_text(encoding="utf-8")))
    print(f"SKILL.md: {entry} / 390")
    failed = entry > 390
    for name, (baseline, topics) in CASES.items():
        text = subprocess.check_output([sys.executable, "-B", SKILL / "scripts/guide.py",
                                       *topics.split()], encoding="utf-8")
        count = entry + len(ENC.encode(text))
        print(f"{name}: {baseline} -> {count} ({1 - count / baseline:.1%} saved)")
        failed |= count > baseline * 0.70
    return int(failed)


if __name__ == "__main__":
    sys.exit(measure())
