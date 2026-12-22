"""Gate cgPilot production stages. State lives in <root>/Stages/state.json.

Commands print what to do next and exit 1 when a gate refuses.
"""
import argparse
import hashlib
import json
import re
import shutil
import struct
import subprocess
import sys
import zlib
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import guide
import motion_check
import self_contact as contacts

CONTACT_FILES = {"self_contact.json", "self_contact_sheet.png"}

STAGES = ("brief", "layout", "models", "lookdev", "rig", "animation", "finish", "final")
DEPS = {
    "brief": (), "layout": ("brief",), "models": ("layout",), "lookdev": ("models",),
    "rig": ("models",), "animation": ("rig",), "finish": ("lookdev", "animation"),
    "final": ("finish",),
}
REQUIRED = {"brief", "layout", "final"}
GROUPS = {"Direction": ("brief", "layout"), "Visual": ("models", "lookdev"),
          "Motion": ("rig", "animation"), "Delivery": ("finish", "final")}
NO_REVIEW = {"brief"}
MAX_ROUNDS = 2
MAX_RECHECKS = 3
FLOOR = 7  # lowest score that clears a look check without the artist. Rounds planned earlier keep their rules.
LOOK_STAGES = {"layout", "models", "lookdev", "finish", "final"}
ZONED = {"models", "lookdev"}
DOCS = Path(__file__).resolve().parents[1] / "stages"
SKILL_FILE = Path(__file__).resolve().parents[1] / "SKILL.md"
DECISION = re.compile(r"^\s*[-*]?\s*(KEEP|FIX|MINOR|NEEDS[ _]EVIDENCE)\s*\|\s*(.+?)\s*$", re.M)
VERDICT = re.compile(r"^\s*VERDICT\s*\|\s*(PASS|BLOCK)\b", re.M)
VIEWS = ("front", "back", "left", "right", "top", "three_quarter")
REFERENCE_STAGES = {"layout", "models", "lookdev", "rig", "animation", "finish"}
COMPARED = {"models", "lookdev", "animation"}
REFERENCE = re.compile(r"^references?\b", re.I)
MEDIA = {".png", ".jpg", ".jpeg", ".exr", ".mp4", ".mov", ".webm", ".gif"}


def report_order(path):
    """A role's report comes before its same-round rechecks: reviewer.md, reviewer-recheck1.md, ..."""
    role, _, kind = path.stem.partition("-recheck")
    return role, bool(_), kind.zfill(3), path.name


def work_subjects(decisions, role, frames=None):
    """Only result reports and their same-round rechecks count as work."""
    subjects = set()
    for _, check, report in decisions:
        name = Path(report).stem.lower().replace("_", "-").removeprefix("cgpilot-")
        if re.fullmatch(role + r"(?:-recheck[0-9]+)?", name) and not REFERENCE.match(check):
            subject, _, detail = check.partition(":")
            if frames:
                cited = re.findall(r"\bf(?:rames?)?\s*(-?\d+)\b", detail, re.I)
                if not any(frames[0] <= int(f) <= frames[1] for f in cited):
                    continue
            subjects.add(subject.strip().lower())
    return subjects


def settle_rechecks(decisions):
    """A same-round recheck by the same role replaces that role's earlier decisions on the same subject.
    The subject is the text before the first colon, such as 'sedan' in 'sedan: rear wheel floats'."""
    key = lambda d: (Path(d[2]).stem.partition("-recheck")[0], d[1].split(":", 1)[0].strip().lower())
    settled = []
    for report in dict.fromkeys(d[2] for d in decisions):
        batch = [d for d in decisions if d[2] == report]
        if "-recheck" in report:
            replaced = {key(d) for d in batch}
            settled = [d for d in settled if key(d) not in replaced]
        settled += batch
    return settled


class Refused(Exception):
    pass


def score_of(check):
    """The score a decision opens with after its subject: 7.5 in 'hills: 7.5/10, layered ridges'."""
    found = re.match(r"\s*(\d+(?:\.\d+)?)\s*/\s*10\b", check.partition(":")[2])
    return float(found.group(1)) if found and float(found.group(1)) <= 10 else None


def validate_zones(stage, heroes, zones, no_zones):
    if stage not in ZONED:
        if zones or no_zones:
            raise Refused("--zone and --no-zones are for Models and Lookdev only.")
        return
    if bool(zones) == no_zones:
        raise Refused(f"{stage.capitalize()} requires --zone ID ... for every noticeable area outside the heroes, "
                      "such as sky, ground and far planes, or --no-zones for a subject on a plain backdrop.")
    seen = {"reference", "completeness", "frame", "light", "materials"}
    for name in [*heroes, *zones]:
        if not re.fullmatch(r"\w[\w.-]*", name) or name.lower() in seen:
            raise Refused(f"Invalid, duplicate or reserved hero or zone ID: {name!r}")
        seen.add(name.lower())


def media_problem(path):
    """Catch placeholders. Whether a real capture is any good stays with the reviewer."""
    name = path.name.lower()
    if name == "manifest.json":
        try:
            found = json.loads(path.read_text(encoding="utf-8-sig"))
        except ValueError:
            found = None
        return "" if isinstance(found, dict) and isinstance(found.get("objects"), list) else "not a scene manifest"
    if name.endswith(".mp4"):
        with path.open("rb") as stream:
            return "" if stream.read(8)[4:] == b"ftyp" else "not an MP4 video"
    if not name.endswith(".png"):
        return ""
    size = png_size(path)
    if not size:
        return "not a PNG image"
    shot = name.startswith(("camera", "look_frame")) or name.endswith("_beauty.png")
    if max(size) < (640 if shot else 64):
        return f"only {size[0]}x{size[1]}"
    return "blank image" if (shot or name.startswith("zone_")) and blank_png(path) else ""


def blank_png(path):
    """True for one flat color. Filtered rows of such an image hold only a handful of byte values."""
    values, unpack = set(), zlib.decompressobj()
    try:
        with path.open("rb") as stream:
            stream.seek(8)
            while len(head := stream.read(8)) == 8 and head[4:] != b"IEND":
                data = stream.read(struct.unpack(">I", head[:4])[0])
                stream.seek(4, 1)
                if head[4:] == b"IDAT":
                    while data:
                        values.update(unpack.decompress(data, 1 << 20))
                        if len(values) > 16:
                            return False
                        data = unpack.unconsumed_tail
    except zlib.error:
        return True
    return True


def validate_inventory(heroes, no_heroes):
    if not isinstance(heroes, list) or bool(heroes) == no_heroes:
        raise Refused("Models requires --hero ID ... or --no-heroes.")
    seen = {"reference", "completeness"}
    for hero in heroes:
        if not isinstance(hero, str) or not re.fullmatch(r"\w[\w.-]*", hero) or hero.lower() in seen:
            raise Refused(f"Invalid, duplicate or reserved Models hero ID: {hero!r}")
        seen.add(hero.lower())


def skill_version():
    try:
        header = SKILL_FILE.read_text(encoding="utf-8-sig").split("---", 2)[1]
    except (OSError, IndexError):
        return "unknown"
    found = re.search(r'^\s+version:\s*"?([0-9][0-9A-Za-z.+-]*)"?\s*$', header, re.M)
    return found.group(1) if found else "unknown"


VERSION = skill_version()


def compatible(started, current):
    """Same major version, or the same minor while the major is 0."""
    try:
        a = tuple(int(x) for x in started.split(".")[:2])
        b = tuple(int(x) for x in current.split(".")[:2])
    except (AttributeError, ValueError):
        return False
    return a == b if a[0] == 0 else a[0] == b[0]


def hero_files(stage, hero):
    """Evidence that belongs to one hero, without the frame sheets of its videos."""
    if stage == "models":
        return [f"{hero}_{v}.png" for v in VIEWS] + [f"{hero}_wire.png"]
    if stage == "lookdev":
        return [f"{hero}_beauty.png", f"{hero}_crop.png"]
    if stage == "rig":
        return [f"{hero}_rom.mp4", f"{hero}_extremes.png", f"{hero}_weights.png"]
    return []


def with_sheets(files):
    return files + [f[:-4] + "_sheet.png" for f in files if f.endswith(".mp4")]


def subject_of(check):
    return check.partition(":")[0].strip().lower()


def png_size(path):
    with path.open("rb") as stream:
        head = stream.read(24)
    return struct.unpack(">II", head[16:24]) if head[:8] == b"\x89PNG\r\n\x1a\n" and len(head) == 24 else None


def manifest_summary(path):
    """The facts an audit needs from a manifest that can hold thousands of objects."""
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        objects = data["objects"]
        types = Counter(o.get("type", "?") for o in objects)
        materials = sorted({m for o in objects for m in o.get("materials", ())})
        bare = sorted(o["name"] for o in objects if o.get("mesh") and o.get("visible_render") is not False
                      and o["mesh"].get("uv_layers") == 0)
        moving = sorted(o["name"] for o in objects if o.get("action"))
        hidden = sum(o.get("visible_render") is False for o in objects)
        largest = sorted((o for o in objects if o.get("mesh") and o.get("visible_render") is not False), reverse=True,
                         key=lambda o: o["mesh"].get("evaluated_faces", o["mesh"].get("faces", 0)))[:12]
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return [f"manifest.json unreadable: {exc}"]

    def some(names, limit=20):
        return ", ".join(names[:limit]) + (f" and {len(names) - limit} more" if len(names) > limit else "") or "none"

    return [
        f"scene: camera {data.get('camera')}, engine {data.get('engine')}, resolution {data.get('resolution')}, "
        f"fps {data.get('fps')}, frames {data.get('frames')}",
        "color: " + ", ".join(f"{k} {data[k]}" for k in ("display", "view_transform", "look", "exposure", "gamma")
                               if k in data),
        f"objects: {len(objects)} ({', '.join(f'{n} {t}' for t, n in types.most_common())}), {hidden} hidden in render",
        "largest rendered meshes: " + some([f"{o['name']} {o['mesh'].get('evaluated_faces', o['mesh'].get('faces', 0))}"
                                   for o in largest]),
        f"materials ({len(materials)}): " + some(materials),
        f"rendered meshes without UVs ({len(bare)}): " + some(bare),
        f"objects with actions ({len(moving)}): " + some(moving),
    ]


def grouped(state):
    return state.get("gate_policy") == "grouped"


def audit_points(state):
    if not grouped(state):
        return {name: name for name in STAGES if name not in NO_REVIEW}
    points = {}
    for label, steps in GROUPS.items():
        for name in reversed(steps):
            if state["stages"][name]["status"] != "skipped":
                points[name] = label
                break
    return points


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def dependents(stage):
    found = []
    for name in STAGES:
        if name not in found and any(d == stage or d in found for d in DEPS[name]):
            found.append(name)
    return found


class Production:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.folder = self.root / "Stages"
        self.file = self.folder / "state.json"

    # state
    def load(self):
        if not self.file.is_file():
            raise Refused(f"No stage state. Run: stage.py init {self.root}")
        return json.loads(self.file.read_text(encoding="utf-8-sig"))

    def save(self, state):
        tmp = self.file.with_suffix(".tmp")
        tmp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        tmp.replace(self.file)

    def log(self, state, stage, event, **extra):
        state["history"].append({"time": now(), "stage": stage, "event": event, **extra})

    def round_dir(self, stage, number):
        return self.folder / stage / f"r{number}"

    def blockers(self, state, stage):
        """Earliest unfinished stages behind stage, looking through skipped ones."""
        found = []
        for dep in DEPS[stage]:
            info = state["stages"][dep]
            if info["status"] == "skipped":
                found += [d for d in self.blockers(state, dep) if d not in found]
            elif info["status"] != "passed" and dep not in found:
                found.append(dep)
        return found

    def satisfied(self, state, stage):
        info = state["stages"][stage]
        if info["status"] == "passed":
            return True
        return info["status"] == "skipped" and all(self.satisfied(state, d) for d in DEPS[stage])

    # commands
    def init(self, skip=(), reason=""):
        if self.file.exists():
            raise Refused("Stage state already exists. Use status, reopen or skip.")
        bad = set(skip) & REQUIRED
        if bad:
            raise Refused(f"Cannot skip {', '.join(sorted(bad))}.")
        if skip and not reason:
            raise Refused("Give --reason for skipped stages.")
        self.folder.mkdir(parents=True, exist_ok=True)
        state = {"version": 1, "gate_policy": "grouped", "cgpilot": VERSION, "stages": {}, "history": []}
        for name in STAGES:
            state["stages"][name] = {"status": "skipped" if name in skip else "pending",
                                     "round": 0, "waivers": [], "reason": reason if name in skip else ""}
        self.log(state, None, "init", skipped=list(skip), reason=reason)
        self.save(state)
        return self.status()

    def status(self):
        state = self.load()
        lines = []
        audits = audit_points(state)
        for name in STAGES:
            info = state["stages"][name]
            extra = f" round {info['round']}" if info["round"] else ""
            if name in audits:
                extra += f" [{audits[name]} audit]"
            lines.append(f"{name:<10} {info['status']}{extra}")
            if info["status"] == "passed":
                lines.extend(f"  MINOR | {note}" for note in info.get("notes", []))
        ready = [n for n in STAGES if state["stages"][n]["status"] in ("pending", "stale", "active", "escalated")
                 and all(self.satisfied(state, d) for d in DEPS[n])]
        active = [n for n in STAGES if state["stages"][n]["status"] in ("active", "escalated")]
        lines.append("active: " + (", ".join(active) or "none"))
        lines.append("can enter: " + (", ".join(ready) or "none"))
        started = state.get("cgpilot")
        if started is None:
            lines.append(f"This project predates cgPilot version records. Current: {VERSION}. "
                         "Check it against the current stages, then run upgrade.")
        elif not compatible(started, VERSION):
            lines.append(f"Project started with cgPilot {started}. Current: {VERSION}. "
                         "Read the release notes, then run upgrade.")
        return "\n".join(lines)

    def upgrade(self):
        state = self.load()
        old = state.get("cgpilot", "none")
        if old == VERSION and grouped(state):
            return f"Project already records cgPilot {VERSION}."
        state["gate_policy"] = "grouped"
        state["cgpilot"] = VERSION
        self.log(state, None, "upgrade", previous=old, current=VERSION)
        self.save(state)
        return f"Project moved from cgPilot {old} to {VERSION}."

    def enter(self, stage):
        state = self.load()
        info = state["stages"][stage]
        if info["status"] == "skipped":
            raise Refused(f"{stage} is skipped for this project.")
        if info["status"] == "passed":
            raise Refused(f"{stage} already passed. Reopen it with a reason to change it.")
        missing = self.blockers(state, stage)
        if missing:
            raise Refused(f"Pass {', '.join(missing)} before entering {stage}.")
        if info["status"] == "escalated":
            raise Refused(f"{stage} needs an artist decision. Run decide.")
        if info["status"] in ("pending", "stale"):
            info["changed"] = info["status"] == "stale"
            info["base"] = info["round"]
            info["round"] += 1
            info["status"] = "active"
            self.round_dir(stage, info["round"]).joinpath("reviews").mkdir(parents=True, exist_ok=True)
            self.log(state, stage, "enter", round=info["round"])
            self.save(state)
        folder = self.round_dir(stage, info["round"])
        guide = (DOCS / f"{STAGES.index(stage)}-{stage}.md").read_text(encoding="utf-8-sig")
        return f"{guide}\nRound {info['round']} folder: {folder}"

    def _motion_inventory(self, state):
        """Use the last upstream inventory, even when checking an older Animation plan."""
        for upstream in ("rig", "models"):
            step = state["stages"][upstream]
            if step["status"] != "passed":
                continue
            path = self.round_dir(upstream, step["round"]) / "evidence/manifest.json"
            try:
                objects = json.loads(path.read_text(encoding="utf-8-sig"))["objects"]
                if not isinstance(objects, list):
                    raise ValueError("Expected an object list")
                meshes = {item["name"] for item in objects if contacts.skinned(item)}
                articulated = any(item.get("type") == "ARMATURE" and item.get("bones", 0) > 0
                                  for item in objects)
                return meshes, articulated
            except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
                raise Refused(f"Cannot determine motion coverage from {path}: {exc}") from exc
        return set(), False

    def _motion_evidence(self, state, folder, files, decisions):
        meshes, articulated = self._motion_inventory(state)
        skin = bool(meshes) or "self_contact.json" in files
        if not skin and not articulated and "dynamics.json" not in files:
            return []
        problems = []
        timing = None
        if "manifest.json" not in files:
            problems.append("Replan Animation with a current manifest.json.")
        else:
            try:
                current = json.loads((folder / "manifest.json").read_text(encoding="utf-8-sig"))
                meshes.update(item["name"] for item in current["objects"] if contacts.skinned(item))
                skin = skin or bool(meshes)
                timing = current["frames"], current["fps"]
            except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
                problems.append(f"Invalid Animation manifest.json: {exc}")
        motion = work_subjects(decisions, "motion-reviewer")
        checks = {"weight", "inertia"}
        scan_frames = None
        if skin:
            checks.add("self-contact")
            if not CONTACT_FILES.issubset(files):
                problems.append("Replan Animation with self_contact.json and self_contact_sheet.png.")
            try:
                scan = json.loads((folder / "self_contact.json").read_text(encoding="utf-8-sig"))
                contacts.validate(scan, meshes)
                scan_frames = scan["frames"]
                if scan["intervals"]:
                    checks.add("crossings")
            except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError) as exc:
                problems.append(f"Invalid self_contact.json: {exc}")
        if "dynamics.json" not in files:
            problems.append("Replan Animation with dynamics.json.")
        try:
            trace = json.loads((folder / "dynamics.json").read_text(encoding="utf-8-sig"))
            motion_check.validate_dynamics(trace, articulated=skin or articulated)
            if timing and (trace["frames"], round(trace["fps"], 3)) != timing:
                raise ValueError("Match frames and delivery FPS in the Animation manifest.json.")
            findings = [d for d in decisions if d[0] in ("KEEP", "MINOR")]
            cited = work_subjects(findings, "motion-reviewer", trace["frames"])
            for subject in sorted((work_subjects(findings, "motion-reviewer") & {"weight", "inertia"}) - cited):
                problems.append(f"Motion Reviewer must cite an in-range frame for {subject} (e.g. f{trace['frames'][0]}).")
            if scan_frames and trace["frames"] != scan_frames:
                raise ValueError("Use the same frame range as self_contact.json.")
        except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError) as exc:
            problems.append(f"Invalid dynamics.json: {exc}")
        problems.extend(f"Missing Motion Reviewer decision: {key}" for key in sorted(checks-motion))
        return problems

    def plan(self, stage, heroes=(), frames=(), motion=False, *, no_heroes=False,
             self_contact=False, dynamics=False, carry=(), zones=(), no_zones=False):
        state = self.load()
        info = self._active(state, stage)
        heroes, zones = list(heroes), list(zones)
        if (self_contact or dynamics) and stage != "animation":
            raise Refused("--self-contact and --dynamics apply to Animation only.")
        if no_heroes and stage != "models":
            raise Refused("--no-heroes is for Models only.")
        if stage == "models":
            validate_inventory(heroes, no_heroes)
        if stage == "rig" and not heroes:
            raise Refused("Rig requires --hero with every rigged name. Skip Rig when nothing deforms or articulates.")
        if FLOOR:
            validate_zones(stage, heroes, zones, no_zones)
        files = ["reference.md"] if stage in REFERENCE_STAGES else []
        cam = [f"camera_f{int(f):04d}.png" for f in frames] or ["camera.png"]
        if stage == "layout":
            files += cam + ["elements.md"] + (["playblast_camera.mp4"] if motion else [])
        elif stage == "models":
            files += cam + ["manifest.json", "elements.md"]
        elif stage == "lookdev":
            files += [c.replace(".png", "_beauty.png") for c in cam] + ["manifest.json"]
        elif stage == "rig":
            files += ["manifest.json"]
        elif stage == "animation":
            files += ["playblast_camera.mp4", "playblast_alt.mp4", "worst_frames.png"]
            meshes, articulated = self._motion_inventory(state)
            if meshes or self_contact:
                files.extend(sorted(CONTACT_FILES))
            if meshes or articulated or dynamics or self_contact:
                files.extend(["manifest.json", "dynamics.json"])
        elif stage == "finish":
            files += ["delivery_check.md", "matched_frames.png"]
        elif stage == "final":
            files += ["delivery_check.md", "playback.md"]
        for h in heroes:
            files += hero_files(stage, h)
        if FLOOR:
            if stage in ("layout", "models", "finish"):
                files.append("look_frame.png")
            if stage == "finish":
                files.append("manifest.json")
            files += [f"zone_{z}.png" for z in zones]
        files = with_sheets(files)
        if stage in COMPARED or (FLOOR and stage == "layout"):
            files.append("reference_compare.png")
        folder = self.round_dir(stage, info["round"]) / "evidence"
        folder.mkdir(parents=True, exist_ok=True)
        plan = {"stage": stage, "heroes": heroes, "files": files}
        if no_heroes:
            plan["no_heroes"] = True
        if FLOOR:
            plan.update(floor=FLOOR, zones=zones)
        copied = self._carry_forward(state, stage, heroes, carry, folder) if carry else []
        if copied:
            plan["carried"] = {name.lower(): files for name, files in copied}
        done = {name for _, names in copied for name in names}
        (folder / "plan.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
        self.log(state, stage, "plan", round=info["round"], files=len(files))
        self.save(state)
        note = f"\nCarried from round {info['round'] - 1}: " + ", ".join(n for n, _ in copied) if copied else ""
        return "Capture into {}:\n{}".format(folder, "\n".join("  " + f for f in files if f not in done)) + note

    def _carry_forward(self, state, stage, heroes, carry, folder):
        """Copy evidence of unchanged subjects the previous round cleared, so only changed work is captured."""
        info = state["stages"][stage]
        if not grouped(state):
            raise Refused("Run upgrade before using --carry.")
        old = self.round_dir(stage, info["round"] - 1)
        if not (old / "evidence" / "plan.json").is_file():
            raise Refused("--carry needs a planned previous round.")
        allowed = {"reference": "reference"} if stage in REFERENCE_STAGES else {}
        if stage in ("models", "rig"):
            allowed.update({h.lower(): h for h in heroes})
        if stage == "rig" and info.get("changed") and info["round"] - 1 == info.get("base"):
            allowed = {"reference": "reference"}  # a reopened Models step may have changed the topology
        if stage == "models":
            for name in self._reopened_heroes(state, info, heroes):
                allowed.pop(name, None)
        prior = self.decisions(stage, info["round"] - 1)
        copied = []
        for name in dict.fromkeys(n.lower() for n in carry):
            if name not in allowed:
                raise Refused(f"Cannot carry {name}. Carry reference, or a planned hero at Models and Rig "
                              "that did not cause a reopen.")
            verdicts = [v for v, check, _ in prior if subject_of(check) == name]
            if not verdicts or set(verdicts) != {"KEEP"}:
                raise Refused(f"Cannot carry {name}. Round {info['round'] - 1} must hold only KEEP decisions on it.")
            if self._below_floor(stage, info, info["round"] - 1, [d for d in prior if subject_of(d[1]) == name]):
                raise Refused(f"Cannot carry {name}. Its score is below the floor.")
            names = ["reference.md"] if name == "reference" else with_sheets(hero_files(stage, allowed[name]))
            for f in names:
                source, target = old / "evidence" / f, folder / f
                if not source.is_file():
                    raise Refused(f"Cannot carry {name}. Round {info['round'] - 1} lacks {f}.")
                if target.is_file() and target.read_bytes() != source.read_bytes():
                    raise Refused(f"Cannot carry {name}. {f} already changed in this round. Review it instead.")
            copied.append((name, names))
        for _, names in copied:
            for f in names:
                shutil.copy2(old / "evidence" / f, folder / f)
        return copied

    def _reopened_heroes(self, state, info, heroes):
        """Heroes a reopened Models step must review again: those its reasons name, or all when none is named."""
        if not info.get("changed") or info["round"] - 1 != info.get("base"):
            return set()
        reasons = []
        for event in state["history"]:
            if event["stage"] == "models" and event["event"] == "passed":
                reasons = []
            elif event["stage"] == "models" and event["event"] == "reopen":
                reasons.append(event["reason"])
        if not reasons:
            return set()  # an earlier stage reopened, the models themselves drew no finding
        names = {h.lower() for h in heroes}
        text = "\n".join(reasons)
        return {n for n in names if re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", text, re.I)} or names

    def _plan(self, stage, number):
        path = self.round_dir(stage, number) / "evidence" / "plan.json"
        return json.loads(path.read_text(encoding="utf-8-sig")) if path.is_file() else {}

    def _waived(self, stage, info, number):
        """Checks the artist waived for a round. A waived subject stays waived while it is carried unchanged."""
        carried = self._carried(stage, number)
        found = {w["check"] for w in info["waivers"] if w["round"] == number}
        if carried and number > 1:
            found |= {c for c in self._waived(stage, info, number - 1) if subject_of(c) in carried}
        return found

    def _below_floor(self, stage, info, number, decisions):
        floor = self._plan(stage, number).get("floor")
        if not floor or stage not in LOOK_STAGES:
            return []
        waived = self._waived(stage, info, number)
        return [f"Below {floor}/10: {check} ({report}). Fix it, or let the artist waive it."
                for verdict, check, report in decisions if verdict in ("KEEP", "MINOR") and check not in waived
                and subject_of(check) != "reference"
                and (score := score_of(check)) is not None and score < floor]

    def _look_problems(self, stage, info, plan, decisions):
        """The look gate: real captures, a scored decision per frame, hero and zone, nothing below the floor."""
        if not plan.get("floor"):
            return []
        folder = self.round_dir(stage, info["round"]) / "evidence"
        problems = [f"Unusable evidence: {f}, {why}. Capture it again." for f in plan["files"]
                    if (folder / f).is_file() and (folder / f).stat().st_size and (why := media_problem(folder / f))]
        if stage not in LOOK_STAGES:
            return problems
        required = ["frame"]
        if stage == "models":
            required += plan["heroes"]
        if stage == "lookdev":
            required += ["light", "materials"]
        required += plan["zones"]
        waived, carried = self._waived(stage, info, info["round"]), plan.get("carried", {})
        judged = {}
        for verdict, check, report in decisions:
            if re.fullmatch(r"(?:cgpilot-)?reviewer(?:-recheck[0-9]+)?", Path(report).stem.lower().replace("_", "-")):
                judged.setdefault(subject_of(check), []).append((verdict, check))
        for name in required:
            found = judged.get(name.lower(), [])
            if not found:
                if stage != "models" or name not in plan["heroes"]:  # Models reports missing heroes itself
                    problems.append(f"Missing Reviewer decision: {name}")
            elif name.lower() not in carried and all(v in ("KEEP", "MINOR") and c not in waived
                                                     and score_of(c) is None for v, c in found):
                problems.append(f"Unscored: {name}. Open the decision with its score: KEEP | {name}: 8/10, <evidence>.")
        return problems + self._below_floor(stage, info, info["round"], decisions)

    def _carried(self, stage, number):
        return self._plan(stage, number).get("carried", {})

    def decisions(self, stage, number):
        """Decisions of a round, starting with those carried from the round before it."""
        carried = self._carried(stage, number)
        kept = []
        if carried and number > 1:
            for verdict, check, report in self.decisions(stage, number - 1):
                if subject_of(check) in carried:
                    kept.append((verdict, check, report.partition("-recheck")[0].removesuffix(".md") + ".md"))
        return settle_rechecks(kept + self.raw_reports(self.round_dir(stage, number)))

    def _stale_carries(self, stage, number):
        """A carry holds only while its evidence and the earlier KEEP decisions stand."""
        problems = []
        now_dir, old_dir = (self.round_dir(stage, n) / "evidence" for n in (number, number - 1))
        carried = self._carried(stage, number)
        prior = self.decisions(stage, number - 1) if carried else []
        for name, files in carried.items():
            verdicts = {v for v, check, _ in prior if subject_of(check) == name}
            same = all((now_dir / f).is_file() and (old_dir / f).is_file()
                       and (now_dir / f).read_bytes() == (old_dir / f).read_bytes() for f in files)
            if verdicts != {"KEEP"} or not same:
                problems.append(f"Carried {name} changed. Plan again without carrying it and review it.")
        return problems

    def sheets(self, stage):
        """Tile each Models hero's six angles into one image. The full-size views stay as evidence."""
        info = self._active(self.load(), stage)
        folder = self.round_dir(stage, info["round"]) / "evidence"
        if stage != "models" or not (folder / "plan.json").is_file():
            raise Refused("sheets needs a Models evidence plan.")
        if not shutil.which("ffmpeg"):
            raise Refused("sheets needs ffmpeg on PATH. Send the single views instead.")
        plan = json.loads((folder / "plan.json").read_text(encoding="utf-8-sig"))
        written = []
        for hero in plan["heroes"]:
            if hero.lower() in plan.get("carried", {}):
                continue
            views = [folder / f"{hero}_{v}.png" for v in VIEWS]
            missing = [p.name for p in views if not p.is_file()]
            if missing:
                raise Refused(f"Capture {', '.join(missing)} first.")
            out = folder / f"{hero}_sheet.png"
            cell = "scale=840:840:force_original_aspect_ratio=decrease,pad=840:ih:(ow-iw)/2:0,setsar=1,format=rgb24"
            graph = ";".join(f"[{i}:v]{cell}[v{i}]" for i in range(len(views)))
            tiles = "".join(f"[v{i}]" for i in range(len(views)))
            # Views of one hero share a size, so two rows of three stack without gaps.
            graph += f";{tiles[:12]}hstack=3[a];{tiles[12:]}hstack=3[b];[a][b]vstack"
            command = ["ffmpeg", "-v", "error", "-y"]
            for p in views:
                command += ["-i", str(p)]
            run = subprocess.run(command + ["-filter_complex", graph, "-frames:v", "1", str(out)],
                                 capture_output=True, text=True, encoding="utf-8", errors="replace")
            if run.returncode:
                raise Refused(f"Cannot tile {hero}. Render its six views at one size. {run.stderr.strip()[-300:]}")
            written.append(f"{out.name}: {', '.join(VIEWS[:3])} / {', '.join(VIEWS[3:])}")
        return "\n".join(written) or "Every hero is carried. No sheet needed."

    def audit(self, stage):
        """Write audit.md: the mechanical facts of the group, so the Gatekeeper reads one short file."""
        state = self.load()
        info = self._active(state, stage)
        label = audit_points(state).get(stage)
        if not label:
            raise Refused(f"{stage} has no audit. See status.")
        steps = GROUPS[label] if grouped(state) else (stage,)
        verdict = self._gate_problems(state, stage)
        problems = [p for p in self.check(stage)[0] if p not in verdict]
        folder = self.round_dir(stage, info["round"])
        digest, before = self._audit_id(state, stage), self._packet_id(folder)
        if digest != before and (folder / "gatekeeper.md").is_file():
            # The earlier verdict judged other files. Keep it for the record, out of the gate.
            (folder / "gatekeeper.md").replace(folder / f"gatekeeper-{before or 'before-packet'}.md")
        lines = [f"# {label} audit packet", "", "Written by stage.py from files on disk.", f"Audit ID: {digest}", "",
                 "## Script check", "", *([f"- {p}" for p in problems] or ["- No gap found."])]
        for name in steps:
            step = state["stages"][name]
            lines += ["", f"## {name}: {step['status']}" + (f", round {step['round']}" if step["round"] else "")]
            if step["status"] == "skipped":
                lines.append(f"- reason: {step['reason']}")
            if step["round"]:
                lines += self._audit_step(name, step)
            events = [h for h in state["history"] if h["stage"] == name
                      and h["event"] in ("passed", "approve", "waive", "decide", "reopen", "skip", "unskip", "escalated")]
            if events:
                lines += ["", "Events:"] + ["- " + ", ".join(f"{k}: {v}" for k, v in h.items()
                                                             if k != "stage" and v not in ("", [])) for h in events]
        out = folder / "audit.md"
        out.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return f"{out}\n" + ("Close the listed gaps, then run audit again." if problems else "Send it to the Gatekeeper.")

    def _audit_id(self, state, stage):
        """Digest of the evidence and reviews the audit of this stage covers."""
        label = audit_points(state).get(stage)
        digest = hashlib.sha256()
        for name in GROUPS[label] if grouped(state) and label else (stage,):
            step = state["stages"][name]
            if step["status"] == "skipped" or not step["round"]:
                continue
            folder = self.round_dir(name, step["round"])
            for path in sorted(p for part in ("evidence", "reviews") for p in (folder / part).glob("*")
                               if p.is_file() and not p.name.startswith(".")):
                digest.update(path.relative_to(self.folder).as_posix().encode() + b"\0")
                with path.open("rb") as stream:
                    digest.update(hashlib.file_digest(stream, "sha256").digest())
        return digest.hexdigest()[:12]

    @staticmethod
    def _packet_id(folder):
        packet = folder / "audit.md"
        found = re.search(r"^Audit ID: (\w+)$", packet.read_text(encoding="utf-8-sig"), re.M) if packet.is_file() else None
        return found.group(1) if found else None

    def _gate_problems(self, state, stage):
        folder = self.round_dir(stage, state["stages"][stage]["round"])
        gate = folder / "gatekeeper.md"
        if stage not in audit_points(state) and not gate.exists():
            return []
        found = VERDICT.findall(gate.read_text(encoding="utf-8-sig")) if gate.is_file() else []
        if not found:
            return ["No gatekeeper verdict in gatekeeper.md."]
        if found[-1] != "PASS":
            return ["Gatekeeper verdict is BLOCK."]
        packet = self._packet_id(folder)
        if packet and packet != self._audit_id(state, stage):
            return ["Evidence or reviews changed after the Gatekeeper's audit. Run audit and ask for a new verdict."]
        return []

    def _audit_step(self, name, step):
        folder = self.round_dir(name, step["round"])
        plan = folder / "evidence" / "plan.json"
        lines = []

        def when(path):
            return datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).strftime("%m-%d %H:%M:%S")

        if plan.is_file():
            data = json.loads(plan.read_text(encoding="utf-8-sig"))
            carried = {f: s for s, files in data.get("carried", {}).items() for f in files}
            lines += ["", "Evidence (UTC file time):"]
            for f in data["files"]:
                path = folder / "evidence" / f
                if not path.is_file():
                    lines.append(f"- {f}: MISSING")
                    continue
                size = png_size(path) if path.suffix.lower() == ".png" else None
                lines.append(f"- {f}: {path.stat().st_size} bytes" + (f", {size[0]}x{size[1]}" if size else "")
                             + f", {when(path)}" + (", carried" if f in carried else ""))
            if "manifest.json" in data["files"] and (folder / "evidence/manifest.json").is_file():
                lines += ["", "Manifest:"] + ["- " + x for x in manifest_summary(folder / "evidence/manifest.json")]
        reports = sorted((folder / "reviews").glob("*.md"), key=report_order)
        if reports:
            lines += ["", "Reports:"] + [f"- {p.name}: {when(p)}" for p in reports]
            carried = self._carried(name, step["round"])
            lines += ["", "Decisions in force:"] + [
                f"- {v} | {c} ({r}{', carried' if subject_of(c) in carried else ''})"
                for v, c, r in self.decisions(name, step["round"])]
        waivers = [w for w in step["waivers"] if w["round"] == step["round"]]
        if waivers:
            lines += ["", "Waivers:"] + [f"- {w['check']}: {w['artist']}" for w in waivers]
        return lines

    @staticmethod
    def raw_reports(folder):
        decisions = []
        for report in sorted((folder / "reviews").glob("*.md"), key=report_order):
            for verdict, check in DECISION.findall(report.read_text(encoding="utf-8-sig")):
                decisions.append((verdict.replace("_", " "), check, report.name))
        return decisions

    def carry(self, state, stage, decisions):
        info = state["stages"][stage]
        if not grouped(state) or info["round"] - info.get("base", 0) < MAX_ROUNDS:
            return []
        previous = self.decisions(stage, info["round"] - 1)

        def key(item):
            verdict, check, report = item
            return verdict, check, report.partition("-recheck")[0].removesuffix(".md")

        prior = {key(item) for item in previous}
        return [item for item in decisions if item[0] == "MINOR" and not REFERENCE.match(item[1])
                and key(item) in prior]

    def check(self, stage):
        """Return (problems, decisions) for the current round without changing state."""
        state = self.load()
        info = self._active(state, stage)
        folder = self.round_dir(stage, info["round"])
        problems = []
        plan = folder / "evidence" / "plan.json"
        required = []
        evidence = {"files": []}
        if stage not in NO_REVIEW:
            if not plan.is_file():
                problems.append("No evidence plan. Run plan.")
            else:
                evidence = json.loads(plan.read_text(encoding="utf-8-sig"))
                if stage == "models":
                    try:
                        validate_inventory(evidence.get("heroes"), evidence.get("no_heroes") is True)
                    except Refused as exc:
                        problems.append(str(exc))
                    else:
                        required = ["reference", "completeness", *evidence["heroes"]]
                elif stage == "rig":
                    required = evidence.get("heroes", [])
                    if not required:
                        problems.append("Replan Rig with --hero and every rigged name.")
                for name in evidence["files"]:
                    path = folder / "evidence" / name
                    if not path.is_file() or path.stat().st_size == 0:
                        problems.append(f"Missing evidence: {name}")
        decisions = self.decisions(stage, info["round"])
        problems += self._stale_carries(stage, info["round"])
        if stage not in NO_REVIEW and not decisions:
            problems.append("No reviewer decisions in reviews/*.md.")
        if stage == "models":
            subjects = {check.partition(":")[0].strip().lower() for _, check, _ in decisions}
            problems.extend(f"Missing Models decision: {key}" for key in required if key.lower() not in subjects)
        elif stage in REFERENCE_STAGES and decisions and not any(REFERENCE.match(c) for _, c, _ in decisions):
            problems.append("No reference decision. The stage's reviewer judges the reference first: "
                            "KEEP | reference: <subject>.")
        if stage in ("layout", "lookdev", "finish") and decisions and all(REFERENCE.match(c) for _, c, _ in decisions):
            problems.append(f"No decision on the {stage} work, only on its reference.")
        if stage in ("rig", "animation"):
            if not any(REFERENCE.match(check) and re.fullmatch(
                    r"(?:cgpilot-)?motion-reviewer(?:-reference)?(?:-recheck[0-9]+)?",
                    Path(report).stem.lower().replace("_", "-"))
                    for _, check, report in decisions):
                problems.append("Missing Motion Reviewer reference decision.")
            motion = work_subjects(decisions, "motion-reviewer")
            if not motion:
                problems.append(f"Missing Motion Reviewer decision on the {stage}.")
            problems.extend(f"Missing Rig decision: {hero}" for hero in required if hero.lower() not in motion)
            if stage == "animation":
                if not work_subjects(decisions, "reviewer"):
                    problems.append("Missing Reviewer decision on the animation.")
                problems += self._motion_evidence(state, folder / "evidence", evidence["files"], decisions)
        if stage != "models" or required:
            problems += self.reused_evidence(stage, info)
        problems += self._look_problems(stage, info, evidence, decisions)
        waived = self._waived(stage, info, info["round"])
        carried = self.carry(state, stage, decisions)
        for verdict, check, report in decisions:
            if verdict != "KEEP" and check not in waived and (verdict, check, report) not in carried:
                problems.append(f"Open {verdict}: {check} ({report})")
        if stage == "finish" and grouped(state) and (info.get("render_approval") or {}).get("look") != self._look(state):
            problems.append("No artist approval of the current light and animation for the final render. "
                            "Show the test frames and playback, then run approve --artist.")
        rechecks = [int(n) for p in (folder / "reviews").glob("*-recheck*.md")
                    if (n := p.stem.rpartition("-recheck")[2]).isdigit()]
        if max(rechecks, default=0) >= MAX_RECHECKS and any(p.startswith(("Open ", "Below ")) for p in problems):
            problems.append(f"{max(rechecks)} rechecks in this round. Stop rechecking and run next-round, "
                            "which asks the artist once the rounds are used.")
        return problems + self._gate_problems(state, stage), decisions

    def reused_evidence(self, stage, info):
        """A recheck needs new captures: flag media copied unchanged from the previous round
        for anything that round left open."""
        if info["round"] <= 1:
            return []
        now_dir = self.round_dir(stage, info["round"])
        old_dir = self.round_dir(stage, info["round"] - 1)
        plan = now_dir / "evidence" / "plan.json"
        if not plan.is_file():
            return []
        plan = json.loads(plan.read_text(encoding="utf-8-sig"))
        heroes = [h.lower() for h in plan.get("heroes", [])]
        zones = {f"zone_{z}.png": z.lower() for z in plan.get("zones", [])}
        waived = {w["check"] for w in info["waivers"] if w["round"] == info["round"] - 1}
        carried = {f for files in plan.get("carried", {}).values() for f in files}
        open_subjects = []
        for report in (old_dir / "reviews").glob("*.md"):
            for verdict, check in DECISION.findall(report.read_text(encoding="utf-8-sig")):
                low = (plan.get("floor") and subject_of(check) != "reference"
                       and score_of(check) is not None and score_of(check) < plan["floor"])
                if (verdict != "KEEP" or low) and check not in waived:
                    open_subjects.append(check.split(":")[0].strip().lower().replace(" ", "_"))
        if info.get("changed") and info["round"] - 1 == info.get("base"):
            open_subjects.append("<reopened>")  # the shot changed since the last pass
        if not open_subjects:
            return []
        shot_level_open = any(s not in heroes for s in open_subjects)
        problems = []
        for name in plan["files"]:
            new, old = now_dir / "evidence" / name, old_dir / "evidence" / name
            if name in carried or Path(name).suffix.lower() not in MEDIA or not (new.is_file() and old.is_file()):
                continue
            owner = max((h for h in heroes if name.lower().startswith(h + "_")), key=len, default=None)
            if name in zones:
                owner = zones[name]
            touched = (owner in open_subjects) if owner else shot_level_open
            if touched and new.read_bytes() == old.read_bytes():
                problems.append(f"Evidence copied unchanged from round {info['round'] - 1}: {name}. "
                                "Capture it again after the fix.")
        return problems

    def passed(self, stage, artist=""):
        problems, decisions = self.check(stage)
        state = self.load()
        if (stage in ("layout", "final") or (stage == "brief" and not grouped(state))) and not artist:
            problems.append("Record the artist approval with --artist.")
        if problems:
            raise Refused(f"{stage} gate refused:\n" + "\n".join("  " + p for p in problems))
        info = state["stages"][stage]
        if grouped(state):
            info["notes"] = [check for _, check, _ in self.carry(state, stage, decisions)]
        info["status"] = "passed"
        self.log(state, stage, "passed", round=info["round"], artist=artist)
        self.save(state)
        nxt = [n for n in dependents(stage) if state["stages"][n]["status"] in ("pending", "stale")
               and all(self.satisfied(state, d) for d in DEPS[n])]
        return f"{stage} passed. Next: {', '.join(nxt) or 'none'}"

    @staticmethod
    def _look(state):
        """Upstream rounds an approval covers. A new round of any of them asks the artist again."""
        return {name: state["stages"][name]["round"] for name in ("layout", "models", "lookdev", "rig", "animation")}

    def approve(self, stage, artist):
        """Record the artist's go-ahead for the final render, given on test frames and playback."""
        if stage != "finish":
            raise Refused("approve records the go-ahead for the final render at Finish. Use pass --artist elsewhere.")
        if not artist:
            raise Refused("Only the artist can approve the final render. Record who and their words with --artist.")
        state = self.load()
        info = self._active(state, stage)
        info["render_approval"] = {"artist": artist, "look": self._look(state)}
        self.log(state, stage, "approve", round=info["round"], artist=artist)
        self.save(state)
        return "Final render approved. Render the full range."

    def next_round(self, stage):
        state = self.load()
        info = self._active(state, stage)
        limit = MAX_ROUNDS if grouped(state) else 3
        if info["round"] - info.get("base", 0) >= limit:
            info["status"] = "escalated"
            self.log(state, stage, "escalated", round=info["round"])
            self.save(state)
            raise Refused(f"{stage} used {limit} rounds. Ask the artist, then run decide.")
        info["round"] += 1
        self.round_dir(stage, info["round"]).joinpath("reviews").mkdir(parents=True, exist_ok=True)
        self.log(state, stage, "round", round=info["round"])
        self.save(state)
        return f"Round {info['round']} folder: {self.round_dir(stage, info['round'])}"

    def waive(self, stage, check, artist):
        if not artist:
            raise Refused("Only the artist can waive. Record who and why with --artist.")
        state = self.load()
        info = self._active(state, stage)
        info["waivers"].append({"round": info["round"], "check": check, "artist": artist})
        self.log(state, stage, "waive", check=check, artist=artist)
        self.save(state)
        return f"Waived for round {info['round']}: {check}"

    def decide(self, stage, artist, action):
        if not artist:
            raise Refused("Record the artist decision with --artist.")
        state = self.load()
        info = state["stages"][stage]
        if info["status"] != "escalated":
            raise Refused(f"{stage} is not waiting for an artist decision.")
        info["status"] = "active"
        if action == "continue":
            info["base"] = info["round"]
            info["round"] += 1
            self.round_dir(stage, info["round"]).joinpath("reviews").mkdir(parents=True, exist_ok=True)
        self.log(state, stage, "decide", action=action, artist=artist)
        self.save(state)
        if action == "reopen":
            return "Artist chose to reopen an earlier stage. Run reopen on it."
        return f"{stage} active again. Round {info['round']}."

    def reopen(self, stage, reason):
        if not reason:
            raise Refused("Give --reason: the finding and why this stage owns it.")
        state = self.load()
        info = state["stages"][stage]
        if info["status"] == "skipped":
            raise Refused(f"{stage} is skipped. Use unskip first.")
        info["status"] = "stale"
        stale = []
        for name in dependents(stage):
            if state["stages"][name]["status"] in ("passed", "active", "escalated"):
                state["stages"][name]["status"] = "stale"
                stale.append(name)
        self.log(state, stage, "reopen", reason=reason, stale=stale)
        self.save(state)
        return f"{stage} reopened. Stale: {', '.join(stale) or 'none'}. Enter {stage} to start a new round."

    def skip(self, stage, reason, unskip=False):
        state = self.load()
        info = state["stages"][stage]
        if unskip:
            if info["status"] != "skipped":
                raise Refused(f"{stage} is not skipped.")
            info["status"] = "pending"
        else:
            if stage in REQUIRED:
                raise Refused(f"Cannot skip {stage}.")
            if not reason:
                raise Refused("Give --reason.")
            if info["status"] != "pending":
                raise Refused(f"{stage} is {info['status']}. Only pending stages can be skipped.")
            previous = audit_points(state)
            info["status"] = "skipped"
            for owner in audit_points(state).keys() - previous.keys():
                if state["stages"][owner]["status"] == "passed":
                    raise Refused(f"Reopen {owner} before skipping {stage} so its group gets audited.")
        info["reason"] = reason
        self.log(state, stage, "unskip" if unskip else "skip", reason=reason)
        self.save(state)
        return self.status()

    def motion_brief(self, focus):
        info = self._active(self.load(), "animation")
        folder = self.round_dir("animation", info["round"])
        evidence = folder / "evidence"
        digest = hashlib.sha256()
        for path in sorted(evidence.glob("*")):
            if path.is_file() and (path.suffix.lower() in MEDIA or path.name in {"reference.md", "manifest.json"}):
                digest.update(path.name.encode() + b"\0")
                with path.open("rb") as stream:
                    digest.update(hashlib.file_digest(stream, "sha256").digest())
        note = folder / f"first-look-{digest.hexdigest()[:16]}.md"
        if not note.is_file() or not note.read_text(encoding="utf-8").strip():
            return ("First look. Send only intent, reference, timed views and FPS. "
                    "Does it feel natural? What first gives it away, and when? "
                    "Which single fix matters most, if any? No verdict. "
                    f"Save the reply in {note.name} beside reviews/ and repeat this command.")
        return ("Compare matching phases. Judge weight and inertia independently. "
                "Check the visible cause against measurements before correcting it.\n\n"
                + guide.select(["motion/" + guide.FOCUS[focus]]))

    def _active(self, state, stage):
        info = state["stages"][stage]
        if info["status"] != "active":
            raise Refused(f"{stage} is {info['status']}. Enter it first.")
        return info


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    def cmd(name, stage=True):
        c = sub.add_parser(name)
        c.add_argument("root")
        if stage:
            c.add_argument("stage", choices=STAGES)
        return c

    c = cmd("init", stage=False)
    c.add_argument("--skip", nargs="*", default=[], choices=STAGES)
    c.add_argument("--reason", default="")
    cmd("motion", stage=False).add_argument("focus", choices=guide.FOCUS)
    cmd("status", stage=False)
    cmd("upgrade", stage=False)
    cmd("enter")
    c = cmd("plan")
    c.add_argument("--hero", nargs="*", default=[])
    c.add_argument("--no-heroes", action="store_true", help="Models only: explicitly plan no heroes")
    c.add_argument("--zone", nargs="*", default=[], metavar="ID",
                   help="Models and Lookdev: noticeable areas outside the heroes, such as sky, ground, hills")
    c.add_argument("--no-zones", action="store_true", help="Models and Lookdev: subject on a plain backdrop")
    c.add_argument("--frames", nargs="*", type=int, default=[])
    c.add_argument("--motion", action="store_true")
    c.add_argument("--dynamics", action="store_true", help="Animation: review weight and inertia")
    c.add_argument("--self-contact", action="store_true", help="Animation: include deformation and dynamics")
    c.add_argument("--carry", nargs="+", default=[], metavar="ID",
                   help="unchanged subjects the previous round kept: reference, or heroes at Models and Rig")
    cmd("sheets")
    cmd("audit")
    cmd("check")
    c = cmd("pass")
    c.add_argument("--artist", default="")
    c = cmd("approve")
    c.add_argument("--artist", default="")
    cmd("next-round")
    c = cmd("waive")
    c.add_argument("check_name")
    c.add_argument("--artist", default="")
    c = cmd("decide")
    c.add_argument("action", choices=("continue", "accept-waivers", "reopen"))
    c.add_argument("--artist", default="")
    c = cmd("reopen")
    c.add_argument("--reason", default="")
    c = cmd("skip")
    c.add_argument("--reason", default="")
    c.add_argument("--undo", action="store_true")

    a = p.parse_args(argv)
    prod = Production(a.root)
    try:
        if a.cmd == "init":
            out = prod.init(a.skip, a.reason)
        elif a.cmd == "motion":
            out = prod.motion_brief(a.focus)
        elif a.cmd == "status":
            out = prod.status()
        elif a.cmd == "upgrade":
            out = prod.upgrade()
        elif a.cmd == "enter":
            out = prod.enter(a.stage)
        elif a.cmd == "plan":
            out = prod.plan(a.stage, a.hero, a.frames, a.motion, no_heroes=a.no_heroes,
                            self_contact=a.self_contact, dynamics=a.dynamics,
                            carry=a.carry, zones=a.zone, no_zones=a.no_zones)
        elif a.cmd == "sheets":
            out = prod.sheets(a.stage)
        elif a.cmd == "audit":
            out = prod.audit(a.stage)
        elif a.cmd == "check":
            problems, decisions = prod.check(a.stage)
            out = "\n".join([f"{v} | {c} ({r})" for v, c, r in decisions] +
                            (["Gate would refuse:"] + ["  " + x for x in problems] if problems else ["Gate ready."]))
            print(out)
            return int(bool(problems))
        elif a.cmd == "pass":
            out = prod.passed(a.stage, a.artist)
        elif a.cmd == "approve":
            out = prod.approve(a.stage, a.artist)
        elif a.cmd == "next-round":
            out = prod.next_round(a.stage)
        elif a.cmd == "waive":
            out = prod.waive(a.stage, a.check_name, a.artist)
        elif a.cmd == "decide":
            out = prod.decide(a.stage, a.artist, a.action)
        elif a.cmd == "reopen":
            out = prod.reopen(a.stage, a.reason)
        else:
            out = prod.skip(a.stage, a.reason, a.undo)
    except Refused as exc:
        print(exc, file=sys.stderr)
        return 1
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
