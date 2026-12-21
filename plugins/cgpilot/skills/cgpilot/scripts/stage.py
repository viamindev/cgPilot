"""Gate cgPilot production stages. State lives in <root>/Stages/state.json.

Commands print what to do next and exit 1 when a gate refuses.
"""
import argparse
import hashlib
import json
import re
import sys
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
             self_contact=False, dynamics=False):
        state = self.load()
        info = self._active(state, stage)
        heroes = list(heroes)
        if (self_contact or dynamics) and stage != "animation":
            raise Refused("--self-contact and --dynamics apply to Animation only.")
        if no_heroes and stage != "models":
            raise Refused("--no-heroes is for Models only.")
        if stage == "models":
            validate_inventory(heroes, no_heroes)
        files = ["reference.md"] if stage in REFERENCE_STAGES else []
        cam = [f"camera_f{int(f):04d}.png" for f in frames] or ["camera.png"]
        if stage == "layout":
            files += cam + ["elements.md"] + (["playblast_camera.mp4"] if motion else [])
        elif stage == "models":
            files += cam + ["manifest.json", "elements.md"]
            for h in heroes:
                files += [f"{h}_{v}.png" for v in VIEWS] + [f"{h}_wire.png"]
        elif stage == "lookdev":
            files += [c.replace(".png", "_beauty.png") for c in cam] + ["manifest.json"]
            for h in heroes:
                files += [f"{h}_beauty.png", f"{h}_crop.png"]
        elif stage == "rig":
            files += ["manifest.json"]
            for h in heroes:
                files += [f"{h}_rom.mp4", f"{h}_extremes.png", f"{h}_weights.png"]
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
        files += [f[:-4] + "_sheet.png" for f in files if f.endswith(".mp4")]
        if stage in COMPARED:
            files.append("reference_compare.png")
        folder = self.round_dir(stage, info["round"]) / "evidence"
        folder.mkdir(parents=True, exist_ok=True)
        plan = {"stage": stage, "heroes": heroes, "files": files}
        if no_heroes:
            plan["no_heroes"] = True
        (folder / "plan.json").write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
        self.log(state, stage, "plan", round=info["round"], files=len(files))
        self.save(state)
        return "Capture into {}:\n{}".format(folder, "\n".join("  " + f for f in files))

    @staticmethod
    def reports(folder):
        decisions = []
        for report in sorted((folder / "reviews").glob("*.md"), key=report_order):
            for verdict, check in DECISION.findall(report.read_text(encoding="utf-8-sig")):
                decisions.append((verdict.replace("_", " "), check, report.name))
        return settle_rechecks(decisions)

    def carry(self, state, stage, decisions):
        info = state["stages"][stage]
        if not grouped(state) or info["round"] - info.get("base", 0) < MAX_ROUNDS:
            return []
        previous = self.reports(self.round_dir(stage, info["round"] - 1))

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
                for name in evidence["files"]:
                    path = folder / "evidence" / name
                    if not path.is_file() or path.stat().st_size == 0:
                        problems.append(f"Missing evidence: {name}")
        decisions = self.reports(folder)
        if stage not in NO_REVIEW and not decisions:
            problems.append("No reviewer decisions in reviews/*.md.")
        if stage == "models":
            subjects = {check.partition(":")[0].strip().lower() for _, check, _ in decisions}
            problems.extend(f"Missing Models decision: {key}" for key in required if key.lower() not in subjects)
        elif stage in REFERENCE_STAGES and decisions and not any(REFERENCE.match(c) for _, c, _ in decisions):
            problems.append("No reference decision. The stage's reviewer judges the reference first: "
                            "KEEP | reference: <subject>.")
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
        waived = {w["check"] for w in info["waivers"] if w["round"] == info["round"]}
        carried = self.carry(state, stage, decisions)
        for verdict, check, report in decisions:
            if verdict != "KEEP" and check not in waived and (verdict, check, report) not in carried:
                problems.append(f"Open {verdict}: {check} ({report})")
        if stage in audit_points(state) or (folder / "gatekeeper.md").exists():
            gate = folder / "gatekeeper.md"
            found = VERDICT.findall(gate.read_text(encoding="utf-8-sig")) if gate.is_file() else []
            if not found:
                problems.append("No gatekeeper verdict in gatekeeper.md.")
            elif found[-1] != "PASS":
                problems.append("Gatekeeper verdict is BLOCK.")
        return problems, decisions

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
        waived = {w["check"] for w in info["waivers"] if w["round"] == info["round"] - 1}
        open_subjects = []
        for report in (old_dir / "reviews").glob("*.md"):
            for verdict, check in DECISION.findall(report.read_text(encoding="utf-8-sig")):
                if verdict != "KEEP" and check not in waived:
                    open_subjects.append(check.split(":")[0].strip().lower().replace(" ", "_"))
        if info.get("changed") and info["round"] - 1 == info.get("base"):
            open_subjects.append("<reopened>")  # the shot changed since the last pass
        if not open_subjects:
            return []
        shot_level_open = any(s not in heroes for s in open_subjects)
        problems = []
        for name in plan["files"]:
            new, old = now_dir / "evidence" / name, old_dir / "evidence" / name
            if Path(name).suffix.lower() not in MEDIA or not (new.is_file() and old.is_file()):
                continue
            owner = next((h for h in heroes if name.lower().startswith(h + "_")), None)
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
    c.add_argument("--frames", nargs="*", type=int, default=[])
    c.add_argument("--motion", action="store_true")
    c.add_argument("--dynamics", action="store_true", help="Animation: review weight and inertia")
    c.add_argument("--self-contact", action="store_true", help="Animation: include deformation and dynamics")
    cmd("check")
    c = cmd("pass")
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
                            self_contact=a.self_contact, dynamics=a.dynamics)
        elif a.cmd == "check":
            problems, decisions = prod.check(a.stage)
            out = "\n".join([f"{v} | {c} ({r})" for v, c, r in decisions] +
                            (["Gate would refuse:"] + ["  " + x for x in problems] if problems else ["Gate ready."]))
            print(out)
            return int(bool(problems))
        elif a.cmd == "pass":
            out = prod.passed(a.stage, a.artist)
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
