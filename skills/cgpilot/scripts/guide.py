"""Print selected reference sections, retaining each document's scope."""
import argparse
import re
import sys
from pathlib import Path

REFERENCES = Path(__file__).resolve().parents[1] / "references"


def select(topics):
    files = {p.stem: p for p in REFERENCES.glob("*.md")}
    requests = {}
    for topic in topics:
        name, _, anchor = topic.partition("#")
        if name not in files or not anchor:
            raise ValueError(f"Unknown reference: {topic}. Use file#section.")
        requests.setdefault(name, set()).add(anchor)
    output = []
    for name, anchors in requests.items():
        doc = files[name].read_text(encoding="utf-8")
        scope, *parts = re.split(r"(?m)(?=^## )", doc)
        output.append(scope.strip())
        for part in parts:
            titles = re.findall(r"^#{2,3} (.+)$", part, re.M)
            slugs = {re.sub(r"[^a-z0-9 -]", "", t.lower()).replace(" ", "-") for t in titles}
            if anchors & slugs:
                output.append(part.strip())
                anchors -= slugs
        if anchors:
            raise ValueError(f"Unknown section: {name}#{min(anchors)}")
    return "\n\n".join(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topics", nargs="+", metavar="file#section")
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(select(parser.parse_args().topics))
    except ValueError as exc:
        parser.error(str(exc))
