"""Print selected reference sections, retaining each document's scope."""
import argparse
import re
import sys
from pathlib import Path

REFERENCES = Path(__file__).resolve().parents[1] / "references"


LEGACY = {
    "walking": "locomotion", "motion-evidence": "validation", "mechanisms": "mechanisms",
    "hands-and-loaded-actions": "hands", "anatomy-and-joint-limits": "human", "skin-weights": "human",
}

FOCUS = {
    "walk": "locomotion#walking", "body": "human#anatomy-and-joint-limits",
    "hands": "hands#hands-and-loaded-actions", "animal": "animals#gait",
    "machine": "mechanisms#mechanisms", "cloth": "cloth#cloth",
    "general": "fundamentals#weight-and-inertia",
}


def select(topics):
    files = {p.relative_to(REFERENCES).with_suffix("").as_posix(): p
             for p in REFERENCES.rglob("*.md")}
    requests = {}
    for topic in topics:
        name, _, anchor = topic.partition("#")
        name = name.removeprefix("references/").removesuffix(".md")  # links are accepted as written
        if name == "production":  # 0.4.x links
            name = "motion/" + LEGACY.get(anchor, "fundamentals")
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
