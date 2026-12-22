"""Stage gates run offline on temporary project roots."""
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import tomllib
import unittest
import zlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "cgpilot"
sys.path.insert(0, str(SKILL / "scripts"))

import manifest
import stage
from stage import Production, Refused

REVIEW_KEEP = "Looks right.\n\nKEEP | motel: silhouette\nKEEP | sedan: contact\n"
PASS = "All evidence present.\nVERDICT | PASS\n"
REFERENCE_KEEP = "KEEP | reference: motel at night in rain\n" + REVIEW_KEEP


class Gates(unittest.TestCase):
    """Stage order, reviews and audits, on rounds without the look floor, as 0.6.0 planned them."""

    def setUp(self):
        self.enterContext(patch.object(stage, "FLOOR", 0))
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.prod = Production(folder.name)

    def test_projects_record_the_skill_version(self):
        meta = yaml.safe_load((SKILL / "SKILL.md").read_text().split("---", 2)[1])
        self.assertEqual(stage.VERSION, meta["metadata"]["version"])
        self.prod.init()
        self.assertEqual(self.prod.load()["cgpilot"], stage.VERSION)
        self.assertNotIn("upgrade", self.prod.status())

    def test_status_warns_about_another_minor_version(self):
        self.prod.init()
        major, minor, _ = stage.VERSION.split(".")
        for started, warns in ((f"{major}.{minor}.0", False), (f"{major}.{int(minor) + 1}.0", True), (None, True)):
            state = self.prod.load()
            if started is None:
                state.pop("cgpilot")
            else:
                state["cgpilot"] = started
            self.prod.save(state)
            self.assertEqual("run upgrade" in self.prod.status(), warns, started)
        self.assertIn(f"to {stage.VERSION}", self.prod.upgrade())
        self.assertNotIn("run upgrade", self.prod.status())
        self.assertEqual(self.prod.load()["history"][-1]["event"], "upgrade")
        self.assertTrue(stage.compatible("1.2.0", "1.5.3"))
        self.assertFalse(stage.compatible("1.9.0", "2.0.0"))

    def round_folder(self, name):
        info = self.prod.load()["stages"][name]
        return self.prod.round_dir(name, info["round"])

    def capture(self, name, **plan):
        self.prod.plan(name, **plan)
        folder = self.round_folder(name)
        for f in json.loads((folder / "evidence/plan.json").read_text())["files"]:
            (folder / "evidence" / f).write_bytes(b'{"objects":[]}' if f == "manifest.json" else b"x")
        return folder

    def review(self, name, text=None, gate=PASS):
        if text is None:
            text = REFERENCE_KEEP if name in stage.REFERENCE_STAGES else REVIEW_KEEP
            if name == "models":
                text += "KEEP | completeness: full frame verified\n"
        folder = self.round_folder(name)
        role = "motion-reviewer" if name == "rig" else "reviewer"
        (folder / "reviews" / f"{role}.md").write_text(text)
        if gate is not None:
            (folder / "gatekeeper.md").write_text(gate)

    def run_stage(self, name, artist="", **plan):
        self.prod.enter(name)
        self.capture(name, **plan)
        self.review(name)
        if name == "finish":
            self.prod.approve(name, "artist: render it")
        return self.prod.passed(name, artist=artist)

    def open_through_models(self):
        self.prod.init()
        self.prod.enter("brief")
        self.prod.passed("brief", artist="artist: approved")
        self.run_stage("layout", artist="artist: camera ok", frames=[1, 48])
        self.run_stage("models", heroes=["sedan"], frames=[1])

    def test_every_build_stage_plans_and_judges_its_reference(self):
        self.assertEqual(stage.REFERENCE_STAGES, set(stage.STAGES) - {"brief", "final"})
        self.prod.init()
        self.prod.enter("brief")
        self.prod.passed("brief", artist="artist: approved")
        self.prod.enter("layout")
        self.capture("layout", frames=[1])
        plan = json.loads((self.round_folder("layout") / "evidence/plan.json").read_text())["files"]
        self.assertEqual(plan[0], "reference.md")
        self.review("layout", text=REVIEW_KEEP)
        with self.assertRaisesRegex(stage.Refused, "No reference decision"):
            self.prod.passed("layout", artist="artist: camera ok")
        self.review("layout")
        self.prod.passed("layout", artist="artist: camera ok")
        self.prod.enter("models")
        self.prod.plan("models", heroes=["sedan", "motel"], frames=[1, 48])
        files = json.loads((self.round_folder("models") / "evidence/plan.json").read_text())["files"]
        self.assertEqual(len(files), 20)
        self.assertIn("reference_compare.png", files)

    def test_rig_requires_motion_decisions_for_each_planned_rig(self):
        self.open_through_models()
        self.prod.enter("rig")
        folder = self.capture("rig", heroes=["arm", "arm_b"])
        reports = folder / "reviews"
        (reports / "motion-reviewer-reference.md").write_text("KEEP | reference: verified")
        (folder / "gatekeeper.md").write_text(PASS)
        before = self.prod.load()
        with self.assertRaisesRegex(Refused, "arm_b"):
            self.prod.passed("rig")
        self.assertEqual(self.prod.load(), before)
        (reports / "reviewer.md").write_text("KEEP | arm: pose")
        (reports / "motion-reviewer.md").write_text("KEEP | arm_b: arm visible")
        self.assertIn("Missing Rig decision: arm", self.prod.check("rig")[0])
        (reports / "motion-reviewer-recheck1.md").write_text("FIX | arm: limit")
        with self.assertRaisesRegex(Refused, "Open FIX"):
            self.prod.passed("rig")
        self.prod.waive("rig", "arm: limit", "artist accepts limit")
        self.prod.passed("rig")

    def test_motion_brief_starts_blind_then_routes_one_specialty_without_a_gate(self):
        self.open_through_models()
        self.run_stage("rig", heroes=["sedan"])
        self.prod.enter("animation")
        folder = self.capture("animation", dynamics=True)
        before = self.prod.load()
        (folder / "evidence/dynamics.json").write_text("private measurements")
        first = self.prod.motion_brief("walk")
        self.assertIn("First look", first)
        self.assertNotIn("private measurements", first)
        self.assertNotIn("weight", first)
        self.assertNotIn("toe-off", first)
        name = re.search(r"first-look-[0-9a-f]+[.]md", first)
        self.assertIsNotNone(name)
        note = folder / name.group()
        note.write_text("   ")
        self.assertEqual(self.prod.motion_brief("walk"), first)
        note.write_text("Visible hitch on the second step.")
        targeted = self.prod.motion_brief("walk")
        self.assertIn("toe-off", targeted)
        clip = folder / "evidence/playblast_camera.mp4"
        clip.write_bytes(b"y")
        self.assertIn("First look", self.prod.motion_brief("walk"))
        clip.write_bytes(b"x")
        self.assertEqual(self.prod.motion_brief("walk"), targeted)
        self.assertNotIn("opposition", targeted)
        self.assertIn("weight", targeted)
        self.assertIn("inertia", targeted)
        self.assertEqual(self.prod.load(), before)
        self.assertTrue(self.prod.check("animation")[0])

    def test_animation_requires_both_roles_to_review_the_work(self):
        self.open_through_models()
        self.run_stage("rig", heroes=["sedan"])
        self.prod.enter("animation")
        folder = self.capture("animation")
        reports = folder / "reviews"
        (folder / "gatekeeper.md").write_text(PASS)
        (reports / "motion-reviewer-reference.md").write_text("KEEP | reference: verified")
        with self.assertRaises(Refused):
            self.prod.passed("animation")
        motion = reports / "cgpilot_motion_reviewer.md"
        motion.write_text("KEEP | timing: checked")
        with self.assertRaisesRegex(Refused, "Missing Reviewer"):
            self.prod.passed("animation")
        (reports / "cgpilot-reviewer.md").write_text("KEEP | framing: checked")
        motion.write_text("KEEP | reference: verified")
        with self.assertRaisesRegex(Refused, "Missing Motion Reviewer"):
            self.prod.passed("animation")
        motion.write_text("NEEDS EVIDENCE | timing: hold")
        with self.assertRaisesRegex(Refused, "Open NEEDS EVIDENCE"):
            self.prod.passed("animation")
        (reports / "cgpilot_motion_reviewer-recheck1.md").write_text("KEEP | timing: hold")
        self.prod.passed("animation")

    def begin_skin_review(self, *, skinned=True):
        self.open_through_models()
        self.prod.enter("rig")
        folder = self.capture("rig", heroes=["sedan"])
        manifest_data = {"objects": [
            {"type": "ARMATURE", "name": "Controls"},
            {"name": "Outfit", "type": "MESH", "modifiers": ["ARMATURE:Pose"] if skinned else []},
        ]}
        (folder / "evidence/manifest.json").write_text(json.dumps(manifest_data))
        self.review("rig")
        self.prod.passed("rig")
        self.prod.enter("animation")
        folder = self.capture("animation")
        manifest_data.update(frames=[4, 6], fps=24)
        (folder / "evidence/manifest.json").write_text(json.dumps(manifest_data))
        if skinned:
            import motion_check
            trace = motion_check.dynamics([(1, [(0, 0, 1)]*3), (1, [(0, 0, 2)]*3)],
                                          [["foot"], ["foot", "seat"], ["seat"]],
                                          first=4, fps=24, gravity_m_s2=(0, 0, -9.81),
                                          basis="Two equal test masses, stationary transfer")
            (folder / "evidence/dynamics.json").write_text(json.dumps(trace))
        self.review("animation")
        (folder / "reviews/motion-reviewer-reference.md").write_text("KEEP | reference: verified")
        report = folder / "reviews/motion-reviewer.md"
        report.write_text("KEEP | clearance: room clear throughout\n")
        return folder / "evidence", report

    def test_external_clearance_cannot_clear_self_contact(self):
        evidence, report = self.begin_skin_review()
        plan = json.loads((evidence / "plan.json").read_text())
        self.assertIn("self_contact.json", plan["files"])
        self.assertIn("self_contact_sheet.png", plan["files"])
        # A previous plan or a hand-edited list must not bypass a known skin.
        plan["files"] = [f for f in plan["files"] if not f.startswith("self_contact")]
        (evidence / "plan.json").write_text(json.dumps(plan))
        (evidence / "self_contact.json").unlink()
        with self.assertRaisesRegex(Refused, "self_contact.json"):
            self.prod.passed("animation")
        self.prod.plan("animation")
        scan = dict(scene_frames=[4, 6], frames=[4, 6], substeps=2, samples=5,
                    meshes=["Outfit"], intervals=[
                        dict(a=["Outfit", "Top", "chest"], b=["Outfit", "Jeans", "thigh"],
                             first=4.5, last=5.5, peak=5, triangles=3, faces=[7, 42])])
        (evidence / "self_contact.json").write_text(json.dumps(scan))
        with self.assertRaisesRegex(Refused, "self-contact"):
            self.prod.passed("animation")
        report.write_text("KEEP | self-contact: sampled\nKEEP | weight: f5 load checked\nKEEP | inertia: settling f6\n")
        with self.assertRaisesRegex(Refused, "crossings"):
            self.prod.passed("animation")
        report.write_text(report.read_text() + "FIX | crossings: thigh through top at f5\n")
        (report.parent / "motion-reviewer-recheck1.md").write_text("KEEP | clearance: floor clear")
        with self.assertRaisesRegex(Refused, "Open FIX"):
            self.prod.passed("animation")
        scan["intervals"] = []
        (evidence / "self_contact.json").write_text(json.dumps(scan))
        with self.assertRaisesRegex(Refused, "Open FIX"):
            self.prod.passed("animation")
        (report.parent / "motion-reviewer-recheck2.md").write_text("KEEP | crossings: f4–6 rechecked")
        self.prod.passed("animation")

    def test_partial_or_empty_skin_check_stays_open(self):
        evidence, report = self.begin_skin_review()
        report.write_text("KEEP | self-contact: checked\nKEEP | weight: foot planted f4\nKEEP | inertia: recovered f6\n")
        scan = dict(scene_frames=[4, 6], frames=[4, 6], substeps=1, samples=3,
                    meshes=["Outfit"], intervals=[])
        for bad in (None, {}, dict(scan, meshes=[]), dict(scan, meshes=["Prop"]),
                    dict(scan, samples=1), dict(scan, substeps=0), dict(scan, intervals=[{}]),
                    dict(scan, frames=[5, 5], samples=1)):
            with self.subTest(bad=bad):
                (evidence / "self_contact.json").write_text(json.dumps(bad))
                with self.assertRaisesRegex(Refused, "self_contact.json"):
                    self.prod.passed("animation")
        (evidence / "self_contact.json").write_text(json.dumps(scan))
        (evidence / "self_contact_sheet.png").write_bytes(b"")
        with self.assertRaisesRegex(Refused, "self_contact_sheet.png"):
            self.prod.passed("animation")
        (evidence / "self_contact_sheet.png").write_bytes(b"numbered isolates")
        self.prod.passed("animation")

    def test_custom_deformation_can_opt_in_and_rigid_work_stays_unchanged(self):
        evidence, _ = self.begin_skin_review(skinned=False)
        self.assertNotIn("self_contact.json", json.loads((evidence / "plan.json").read_text())["files"])
        self.prod.plan("animation", self_contact=True)
        with self.assertRaisesRegex(Refused, "self_contact.json"):
            self.prod.passed("animation")

    def test_no_pass_for_geometry_only_or_missing_inertia(self):
        evidence, report = self.begin_skin_review()
        (evidence / "self_contact.json").write_text(json.dumps(dict(
            scene_frames=[4, 6], frames=[4, 6], meshes=["Outfit"], samples=3, substeps=1, intervals=[])))
        report.write_text("KEEP | self-contact: isolated pose clear\nKEEP | weight: f4 to f6 foot to seat\n")
        with self.assertRaisesRegex(Refused, "inertia"):
            self.prod.passed("animation")
        (report.parent / "reviewer.md").write_text(REFERENCE_KEEP + "KEEP | inertia: braking")
        with self.assertRaisesRegex(Refused, "inertia"):
            self.prod.passed("animation")
        report.write_text(report.read_text() + "KEEP | inertia: braking f5 and settling checked")
        trace = json.loads((evidence / "dynamics.json").read_text())
        for bad in (None, {}, dict(trace, samples=[]), dict(trace, frames=[2, 4]),
                    dict(trace, basis=""), dict(trace, fps=0), dict(trace, segments=1)):
            (evidence / "dynamics.json").write_text(json.dumps(bad))
            with self.assertRaisesRegex(Refused, "dynamics.json"):
                self.prod.passed("animation")
        (evidence / "dynamics.json").write_text(json.dumps(trace))
        self.prod.passed("animation")

    def test_dynamics_must_cover_the_current_shot_and_delivery_rate(self):
        evidence, report = self.begin_skin_review()
        self.assertIn("manifest.json", json.loads((evidence / "plan.json").read_text())["files"])
        (evidence / "self_contact.json").write_text(json.dumps(dict(
            scene_frames=[4, 6], frames=[4, 6], meshes=["Outfit"], samples=3, substeps=1, intervals=[])))
        report.write_text("KEEP | self-contact: inspected\nKEEP | weight: frame 4 planted\nKEEP | inertia: rest f6\n")
        manifest = evidence / "manifest.json"
        current = json.loads(manifest.read_text())
        for other in (dict(current, fps=30), dict(current, frames=[1, 10]), {}, None):
            manifest.write_text(json.dumps(other))
            with self.assertRaisesRegex(Refused, "manifest.json"):
                self.prod.passed("animation")
        manifest.write_text(json.dumps(current))
        self.prod.passed("animation")

    def test_driven_rigid_motion_needs_weight_and_inertia_without_a_skin(self):
        evidence, report = self.begin_skin_review(skinned=False)
        self.prod.plan("animation", dynamics=True)
        plan = json.loads((evidence / "plan.json").read_text())
        self.assertNotIn("self_contact.json", plan["files"])
        self.assertIn("dynamics.json", plan["files"])
        self.assertIn("manifest.json", plan["files"])
        import motion_check
        trace = motion_check.dynamics([(1, [(0, 0, 1), (1, 0, 1), (2, 0, 1)])], [["track"]]*3,
                                      first=4, fps=24, gravity_m_s2=(0, 0, -9.81), basis="Rail carriage")
        (evidence / "dynamics.json").write_text(json.dumps(trace))
        with self.assertRaisesRegex(Refused, "weight"):
            self.prod.passed("animation")
        report.write_text("KEEP | weight: f4 track carries load\nKEEP | inertia: steady travel f5\n")
        self.prod.passed("animation")

    def test_generic_motion_signoff_and_wrong_shot_do_not_clear_the_load(self):
        evidence, report = self.begin_skin_review()
        (evidence / "self_contact.json").write_text(json.dumps(dict(
            scene_frames=[4, 6], frames=[4, 6], meshes=["Outfit"], samples=3, substeps=1, intervals=[])))
        for note in ("ok", "f280", "24 fps"):
            report.write_text(f"KEEP | self-contact: clear\nKEEP | weight: {note}\nKEEP | inertia: settled")
            problems, _ = self.prod.check("animation")
            for key in ("weight", "inertia"):
                self.assertTrue(any(key in p and "frame" in p for p in problems), problems)

    def test_articulated_mechanism_triggers_dynamics_without_a_skin(self):
        evidence, report = self.begin_skin_review(skinned=False)
        path = self.round_folder("rig") / "evidence/manifest.json"
        path.write_text(json.dumps({"objects": [{"type": "ARMATURE", "name": "Jib", "bones": 3}]}))
        with self.assertRaisesRegex(Refused, "dynamics.json"):
            self.prod.passed("animation")
        self.prod.plan("animation")
        files = json.loads((evidence / "plan.json").read_text())["files"]
        self.assertIn("dynamics.json", files)
        self.assertNotIn("self_contact.json", files)

    def test_motion_reference_belongs_to_specialist(self):
        self.open_through_models()
        self.run_stage("rig", heroes=["sedan"])
        self.prod.enter("animation")
        folder = self.capture("animation")
        self.review("animation")
        reports = folder / "reviews"
        (reports / "motion-reviewer.md").write_text("KEEP | timing: verified")
        before = self.prod.load()
        with self.assertRaisesRegex(Refused, "Motion Reviewer reference"):
            self.prod.passed("animation")
        self.assertEqual(self.prod.load(), before)
        (reports / "cgpilot_motion_reviewer-reference.md").write_text("KEEP | reference: verified")
        self.prod.passed("animation")

    def test_motion_gates_need_a_reference_decision(self):
        self.open_through_models()
        self.prod.enter("rig")
        self.capture("rig", heroes=["sedan"])
        self.assertIn("reference.md", json.loads((self.round_folder("rig") / "evidence/plan.json").read_text())["files"])
        self.review("rig", text=REVIEW_KEEP)
        with self.assertRaisesRegex(stage.Refused, "No reference decision"):
            self.prod.passed("rig")
        self.review("rig", text="NEEDS EVIDENCE | reference: steering turn\n" + REVIEW_KEEP)
        with self.assertRaisesRegex(stage.Refused, "Open NEEDS EVIDENCE: reference"):
            self.prod.passed("rig")
        self.review("rig")
        self.prod.passed("rig")
        self.prod.enter("animation")
        self.prod.plan("animation")
        files = json.loads((self.round_folder("animation") / "evidence/plan.json").read_text())["files"]
        self.assertIn("reference_compare.png", files)

    def test_videos_come_with_frame_sheets_reviewers_can_see(self):
        self.open_through_models()
        self.prod.enter("rig")
        self.prod.plan("rig", heroes=["driver"])
        files = json.loads((self.round_folder("rig") / "evidence/plan.json").read_text())["files"]
        self.assertIn("driver_rom.mp4", files)
        self.assertIn("driver_rom_sheet.png", files)

    def test_reopened_stage_recaptures_shot_views(self):
        self.open_through_models()
        self.prod.reopen("models", reason="final review: sedan wheel floats")
        self.prod.enter("models")
        old = self.prod.round_dir("models", 1) / "evidence"
        new = self.capture("models", heroes=["sedan"], frames=[1]) / "evidence"
        for f in old.iterdir():
            if f.name != "plan.json" and (new / f.name).exists():
                (new / f.name).write_bytes(f.read_bytes())
        self.review("models")
        with self.assertRaisesRegex(stage.Refused, "copied unchanged from round 1: camera_f0001.png"):
            self.prod.passed("models")
        (new / "camera_f0001.png").write_bytes(b"after the fix")
        (new / "reference_compare.png").write_bytes(b"after the fix")
        self.prod.passed("models")

    def test_recheck_needs_new_captures_for_open_findings(self):
        self.open_through_models()
        self.prod.enter("lookdev")
        self.capture("lookdev", heroes=["sedan", "motel"], frames=[1])
        self.review("lookdev", text="KEEP | reference: wet asphalt at night\nFIX | sedan: roughness too low in frame 1\nKEEP | motel: wood\n")
        self.prod.next_round("lookdev")
        old = self.prod.round_dir("lookdev", 1) / "evidence"
        new = self.capture("lookdev", heroes=["sedan", "motel"], frames=[1]) / "evidence"
        for f in old.iterdir():
            if f.name != "plan.json":
                (new / f.name).write_bytes(f.read_bytes())
        self.review("lookdev", text="KEEP | reference: wet asphalt at night\nKEEP | sedan: roughness\nKEEP | motel: wood\n")
        with self.assertRaises(stage.Refused) as refused:
            self.prod.passed("lookdev")
        message = str(refused.exception)
        self.assertIn("copied unchanged from round 1: sedan_beauty.png", message)
        self.assertNotIn("motel_beauty.png", message)
        self.assertNotIn("manifest.json", message)
        for name in ("sedan_beauty.png", "sedan_crop.png", "camera_f0001_beauty.png"):
            (new / name).write_bytes(b"recaptured")
        self.prod.passed("lookdev")

    def test_stage_files_match_script_and_stay_unlinked_from_skill(self):
        for i, name in enumerate(stage.STAGES):
            self.assertTrue((SKILL / "stages" / f"{i}-{name}.md").is_file(), name)
        self.assertNotIn("stages/", (SKILL / "SKILL.md").read_text())

    def test_enter_refuses_before_earlier_gates(self):
        self.prod.init()
        with self.assertRaisesRegex(Refused, "Pass brief"):
            self.prod.enter("layout")
        self.prod.enter("brief")
        with self.assertRaisesRegex(Refused, "Pass models"):
            self.prod.enter("lookdev")

    def test_enter_prints_only_its_own_stage(self):
        self.prod.init()
        text = self.prod.enter("brief")
        self.assertIn("Stage 0", text)
        self.assertNotIn("Stage 1", text)

    def test_four_audits_for_eight_steps(self):
        self.prod.init()
        self.prod.enter("brief")
        self.prod.passed("brief")
        for name in stage.STAGES[1:]:
            self.prod.enter(name)
            folder = self.capture(name, **{"models": {"no_heroes": True}, "rig": {"heroes": ["sedan"]}}.get(name, {}))
            self.review(name, gate=None)
            if name == "animation":
                (folder / "reviews/motion-reviewer.md").write_text(REFERENCE_KEEP)
            if name == "finish":
                self.prod.approve(name, "artist: render it")
            if name in ("layout", "lookdev", "animation", "final"):
                with self.assertRaisesRegex(Refused, "No gatekeeper verdict"):
                    self.prod.passed(name, artist="approved")
                (folder / "gatekeeper.md").write_text(PASS)
            self.prod.passed(name, artist="approved" if name in ("layout", "final") else "")

    def test_late_skip_cannot_drop_an_outstanding_audit(self):
        self.open_through_models()
        with self.assertRaisesRegex(Refused, "Reopen models"):
            self.prod.skip("lookdev", "geometry only")
        self.assertIn("lookdev, rig", self.prod.status())

    def test_legacy_audits_and_round_limit_survive_resume(self):
        self.prod.init()
        state = self.prod.load()
        state.pop("gate_policy")
        state["cgpilot"] = "0.3.4"
        self.prod.save(state)
        self.prod.enter("brief")
        self.prod.passed("brief", artist="approved")
        self.run_stage("layout", artist="approved")
        self.prod.enter("models")
        self.capture("models", no_heroes=True)
        self.review("models", gate=None)
        with self.assertRaisesRegex(Refused, "No gatekeeper verdict"):
            self.prod.passed("models")
        self.prod.next_round("models")
        self.prod.next_round("models")
        with self.assertRaisesRegex(Refused, "used 3 rounds"):
            self.prod.next_round("models")

    def test_short_visual_group_still_gets_an_audit(self):
        self.prod.init(skip=["lookdev"], reason="geometry study")
        self.prod.enter("brief")
        self.prod.passed("brief", artist="approved")
        self.run_stage("layout", artist="approved")
        self.prod.enter("models")
        self.capture("models", no_heroes=True)
        self.review("models", gate=None)
        with self.assertRaisesRegex(Refused, "No gatekeeper verdict"):
            self.prod.passed("models")

    def test_legacy_brief_still_needs_artist_until_upgrade(self):
        self.prod.init()
        state = self.prod.load()
        state.pop("gate_policy")
        state["cgpilot"] = "0.3.4"
        self.prod.save(state)
        self.prod.enter("brief")
        with self.assertRaisesRegex(Refused, "artist"):
            self.prod.passed("brief")
        self.prod.upgrade()
        self.prod.passed("brief")
        self.prod.enter("layout")
        self.capture("layout", frames=[1])
        self.review("layout")
        with self.assertRaisesRegex(Refused, "artist"):
            self.prod.passed("layout")

    def test_pass_needs_evidence_decisions_and_gatekeeper(self):
        self.prod.init()
        self.prod.enter("brief")
        self.prod.passed("brief", artist="a")
        self.prod.enter("layout")
        with self.assertRaisesRegex(Refused, "No evidence plan"):
            self.prod.passed("layout", artist="a")
        self.prod.plan("layout", frames=[1, 48])
        problems, _ = self.prod.check("layout")
        self.assertIn("Missing evidence: camera_f0048.png", problems)
        self.assertIn("No reviewer decisions in reviews/*.md.", problems)
        self.assertIn("No gatekeeper verdict in gatekeeper.md.", problems)

    def test_open_findings_and_block_refuse(self):
        self.prod.init()
        self.prod.enter("brief")
        self.prod.passed("brief", artist="a")
        self.prod.enter("layout")
        self.capture("layout", frames=[1])
        self.review("layout", "FIX | sedan: floats at f48\nNEEDS EVIDENCE | roof: no beauty\n",
                    "VERDICT | PASS\nlater\nVERDICT | BLOCK\n")
        problems, decisions = self.prod.check("layout")
        self.assertEqual([d[0] for d in decisions], ["FIX", "NEEDS EVIDENCE"])
        self.assertIn("Gatekeeper verdict is BLOCK.", problems)
        self.assertTrue(any("Open FIX: sedan" in p for p in problems))

    def test_same_round_recheck_closes_a_fix_by_subject(self):
        self.prod.init()
        self.prod.enter("brief")
        self.prod.passed("brief", artist="a")
        self.prod.enter("layout")
        folder = self.capture("layout", frames=[1])
        self.review("layout", "KEEP | reference: motel\nKEEP | sedan: scale\nFIX | sedan: floats at f48\n"
                              "FIX | roof: tiles missing\n")
        (folder / "reviews/reviewer-recheck1.md").write_text("KEEP | sedan: wheel touches asphalt\n")
        problems, decisions = self.prod.check("layout")
        self.assertEqual([(v, c) for v, c, _ in decisions],
                         [("KEEP", "reference: motel"), ("FIX", "roof: tiles missing"),
                          ("KEEP", "sedan: wheel touches asphalt")])
        self.assertTrue(any("Open FIX: roof" in p for p in problems))
        (folder / "reviews/reviewer-recheck2.md").write_text("KEEP | roof: tiles present\n")
        (folder / "reviews/gatekeeper-notes.md").write_text("FIX | sedan: stays open from another role\n")
        problems, _ = self.prod.check("layout")
        self.assertEqual([p for p in problems if "Open" in p], ["Open FIX: sedan: stays open from another role "
                                                               "(gatekeeper-notes.md)"])

    def model_round(self, **plan):
        self.prod.init()
        self.prod.enter("brief")
        self.prod.passed("brief", artist="approved")
        self.run_stage("layout", artist="approved")
        self.prod.enter("models")
        return self.capture("models", **plan)

    def test_models_reject_missing_decisions_even_with_audit_pass(self):
        self.model_round(heroes=["unit", "unit_b"])
        rows = ["reference", "completeness", "unit", "unit_b"]
        for missing in (["unit"], ["unit", "unit_b"], ["completeness"], rows[1:], ["reference"]):
            with self.subTest(missing=missing):
                self.review("models", "".join(f"KEEP | {key}: verified\n" for key in rows if key not in missing))
                before = self.prod.load()
                problems, _ = self.prod.check("models")
                for key in missing:
                    self.assertIn(f"Missing Models decision: {key}", problems)
                with self.assertRaises(Refused):
                    self.prod.passed("models")
                self.assertEqual(self.prod.load(), before)

    def test_models_require_explicit_inventory(self):
        folder = self.model_round(heroes=["unit"])
        plan = folder / "evidence/plan.json"
        original = plan.read_bytes()
        args = ["plan", str(self.prod.root), "models"]
        for flags in ([], ["--hero"], ["--hero", "unit", "UNIT"], ["--hero", "reference"],
                      ["--hero", "unit", "--no-heroes"], ["--hero", "Completeness"],
                      ["--hero", "a:b"], ["--hero", "../unit"]):
            with self.subTest(flags=flags):
                self.assertEqual(stage.main(args + flags), 1)
                self.assertEqual(plan.read_bytes(), original)
        self.assertEqual(stage.main(args + ["--no-heroes"]), 0)
        self.review("models", "KEEP | reference: match\nKEEP | completeness: full frame")
        self.prod.passed("models")

    def test_models_cannot_pass_with_an_ambiguous_legacy_plan(self):
        plan = self.model_round(no_heroes=True) / "evidence/plan.json"
        data = json.loads(plan.read_text())
        data.pop("no_heroes")
        plan.write_text(json.dumps(data))
        self.review("models")
        with self.assertRaisesRegex(Refused, "--no-heroes"):
            self.prod.passed("models")

    def test_models_cli_blocks_duplicate_and_near_matches(self):
        self.model_round(heroes=["unit", "unit_b"])
        self.review("models", "KEEP | reference: verified\nKEEP | completeness: verified\n"
                    "KEEP | unit_b: unit visible\nKEEP | unit_b: detail\nKEEP | unit mount: aligned\n")
        before = self.prod.load()
        for cmd in ("check", "pass"):
            self.assertEqual(stage.main([cmd, str(self.prod.root), "models"]), 1)
        self.assertEqual(self.prod.load(), before)

    def test_models_recheck_keeps_other_decisions_without_extra_audit(self):
        folder = self.model_round(heroes=["base", "cover"])
        self.review("models", "KEEP | reference: verified\nKEEP | completeness: verified\n"
                    "KEEP | base: secure\nFIX | cover: gap\nNEEDS EVIDENCE | cover: underside", gate=None)
        with self.assertRaisesRegex(Refused, "Open FIX"):
            self.prod.passed("models")
        self.prod.waive("models", "cover: gap", "artist accepts gap")
        with self.assertRaisesRegex(Refused, "Open NEEDS EVIDENCE"):
            self.prod.passed("models")
        (folder / "reviews/reviewer-recheck1.md").write_text("KEEP | cover: underside and gap verified")
        self.assertEqual(self.prod.check("models")[0], [])
        self.prod.passed("models")

    def test_models_waiver_requires_an_actual_decision_in_this_round(self):
        self.model_round(heroes=["piece"])
        self.prod.waive("models", "piece: alignment", "artist accepts offset")
        checks = "KEEP | reference: verified\nKEEP | completeness: verified\n"
        self.review("models", checks)
        with self.assertRaisesRegex(Refused, "Missing Models decision: piece"):
            self.prod.passed("models")
        self.review("models", checks + "FIX | piece: alignment")
        self.assertEqual(self.prod.check("models")[0], [])
        self.prod.next_round("models")
        self.capture("models", heroes=["piece"])
        self.review("models", checks + "FIX | piece: alignment")
        with self.assertRaisesRegex(Refused, "Open FIX"):
            self.prod.passed("models")

    def second_models_round(self, first, *, heroes=("base", "cover")):
        self.model_round(heroes=list(heroes))
        self.review("models", "KEEP | reference: verified\nKEEP | completeness: verified\n" + first)
        self.prod.next_round("models")

    def recapture(self, folder):
        plan = json.loads((folder / "evidence/plan.json").read_text())
        carried = {f for files in plan.get("carried", {}).values() for f in files}
        for f in set(plan["files"]) - carried:
            (folder / "evidence" / f).write_bytes(b'{"objects":[]}' if f == "manifest.json" else b"new")

    def test_carry_brings_kept_subjects_into_the_next_round(self):
        self.second_models_round("KEEP | base: secure\nFIX | cover: gap\n")
        out = self.prod.plan("models", heroes=["base", "cover"], carry=["reference", "BASE"])
        self.assertNotIn("base_front.png", out.split("Carried")[0])
        self.assertIn("cover_front.png", out)
        folder = self.round_folder("models")
        self.recapture(folder)
        self.review("models", "KEEP | completeness: verified\n")
        with self.assertRaisesRegex(Refused, "Missing Models decision: cover"):
            self.prod.passed("models")
        self.review("models", "KEEP | completeness: verified\nKEEP | cover: closed\n")
        self.assertEqual(self.prod.check("models")[0], [])
        self.prod.passed("models")

    def test_carry_refuses_open_unknown_or_blind_subjects(self):
        self.second_models_round("KEEP | base: secure\nFIX | cover: gap\nMINOR | trim: seam\n", heroes=("base", "cover", "trim"))
        for name in ("cover", "trim", "completeness", "other"):
            with self.subTest(name=name), self.assertRaisesRegex(Refused, f"Cannot carry {name}"):
                self.prod.plan("models", heroes=["base", "cover", "trim"], carry=[name])
            self.assertFalse((self.round_folder("models") / "evidence/plan.json").exists())

    def test_carry_never_overwrites_a_new_capture(self):
        self.second_models_round("KEEP | base: secure\nFIX | cover: gap\n")
        evidence = self.round_folder("models") / "evidence"
        evidence.mkdir()
        (evidence / "base_top.png").write_bytes(b"newer")
        with self.assertRaisesRegex(Refused, "base_top.png already changed"):
            self.prod.plan("models", heroes=["base", "cover"], carry=["base"])
        self.assertEqual((evidence / "base_top.png").read_bytes(), b"newer")
        self.assertFalse((evidence / "base_front.png").exists())

    def test_carried_subject_reopens_on_a_finding_or_changed_file(self):
        self.second_models_round("KEEP | base: secure\nFIX | cover: gap\n")
        self.prod.plan("models", heroes=["base", "cover"], carry=["reference", "base"])
        folder = self.round_folder("models")
        self.recapture(folder)
        done = "KEEP | completeness: verified\nKEEP | cover: closed\n"
        self.review("models", done + "FIX | base: now tilted\n")
        with self.assertRaisesRegex(Refused, "Open FIX: base"):
            self.prod.passed("models")
        (folder / "reviews/reviewer-recheck1.md").write_text("KEEP | base: level\n")
        self.assertEqual(self.prod.check("models")[0], [])
        (folder / "evidence/base_front.png").write_bytes(b"edited")
        self.assertIn("Carried base changed. Plan again without carrying it and review it.",
                      self.prod.check("models")[0])

    def test_rig_heroes_are_not_carried_past_a_reopened_model(self):
        self.open_through_models()
        self.run_stage("rig", heroes=["sedan"])
        self.prod.reopen("models", "topology")
        self.prod.enter("models")
        folder = self.capture("models", heroes=["sedan"], frames=[1])
        for f in (folder / "evidence").glob("*.png"):
            f.write_bytes(b"new")
        self.review("models")
        self.prod.passed("models")
        self.prod.enter("rig")
        with self.assertRaisesRegex(Refused, "Cannot carry sedan"):
            self.prod.plan("rig", heroes=["sedan"], carry=["sedan"])
        self.prod.plan("rig", heroes=["sedan"], carry=["reference"])

    def test_a_reopened_hero_cannot_be_carried(self):
        for reason, refused, free in (("base: wheel floats", ["base"], ["cover"]),
                                      ("baseline proportions are off", ["base", "cover"], [])):
            with self.subTest(reason=reason), tempfile.TemporaryDirectory() as root:
                self.prod = stage.Production(root)
                self.model_round(heroes=["base", "cover"])
                self.review("models", "".join(f"KEEP | {s}: ok\n" for s in ("reference", "completeness", "base", "cover")))
                self.prod.passed("models")
                self.prod.reopen("models", reason)
                self.prod.enter("models")
                for hero in refused:
                    with self.assertRaisesRegex(Refused, f"Cannot carry {hero}"):
                        self.prod.plan("models", heroes=["base", "cover"], carry=[hero])
                self.prod.plan("models", heroes=["base", "cover"], carry=["reference", *free])

    def test_a_verdict_covers_only_the_files_it_judged(self):
        self.open_through_models()
        self.prod.enter("lookdev")
        folder = self.capture("lookdev", heroes=["sedan"], frames=[1])
        self.review("lookdev", gate=None)
        self.prod.audit("lookdev")
        (folder / "gatekeeper.md").write_text(PASS)
        self.assertEqual(self.prod.check("lookdev")[0], [])
        self.prod.audit("lookdev")
        self.assertTrue((folder / "gatekeeper.md").is_file())
        (folder / "evidence/sedan_crop.png").write_bytes(b"new light")
        with self.assertRaisesRegex(Refused, "changed after the Gatekeeper"):
            self.prod.passed("lookdev")
        self.prod.audit("lookdev")
        self.assertNotIn("changed after", (folder / "audit.md").read_text())
        self.assertFalse((folder / "gatekeeper.md").exists())
        self.assertEqual(len(list(folder.glob("gatekeeper-*.md"))), 1)
        with self.assertRaisesRegex(Refused, "No gatekeeper verdict"):
            self.prod.passed("lookdev")

    def test_a_reference_decision_alone_does_not_clear_the_work(self):
        self.open_through_models()
        self.prod.enter("lookdev")
        self.capture("lookdev", heroes=["sedan"], frames=[1])
        self.review("lookdev", "KEEP | reference: wet asphalt\n")
        with self.assertRaisesRegex(Refused, "No decision on the lookdev work"):
            self.prod.passed("lookdev")

    def test_the_final_render_waits_for_the_artist(self):
        self.open_through_models()
        self.prod.skip("rig", "still")
        self.prod.skip("animation", "still")
        self.run_stage("lookdev", heroes=["sedan"], frames=[1])
        self.prod.enter("finish")
        self.capture("finish")
        self.review("finish")
        with self.assertRaisesRegex(Refused, "No artist approval"):
            self.prod.passed("finish")
        with self.assertRaisesRegex(Refused, "Only the artist"):
            self.prod.approve("finish", "")
        with self.assertRaisesRegex(Refused, "at Finish"):
            self.prod.approve("lookdev", "artist: yes")
        self.assertEqual(stage.main(["approve", str(self.prod.root), "finish", "--artist", "artist: yes"]), 0)
        self.prod.passed("finish")
        self.prod.reopen("finish", "comp edge")
        self.prod.enter("finish")
        self.assertFalse(any("No artist approval" in p for p in self.prod.check("finish")[0]))
        self.prod.reopen("lookdev", "warmer key")
        self.prod.enter("lookdev")
        self.capture("lookdev", heroes=["sedan"], frames=[1])
        for f in (self.round_folder("lookdev") / "evidence").glob("*.png"):
            f.write_bytes(b"warmer")
        self.review("lookdev")
        self.prod.passed("lookdev")
        self.prod.enter("finish")
        self.assertTrue(any("No artist approval" in p for p in self.prod.check("finish")[0]))

    def test_rig_needs_named_rigs(self):
        self.open_through_models()
        self.prod.enter("rig")
        with self.assertRaisesRegex(Refused, "Rig requires --hero"):
            self.prod.plan("rig")

    def test_copied_views_belong_to_the_longest_matching_hero(self):
        heroes = ["base", "base_door"]
        folder = self.model_round(heroes=heroes)
        self.review("models", "".join(f"KEEP | {s}: ok\n" for s in ("reference", "completeness", "base"))
                    + "FIX | base_door: hinge\n")
        self.prod.next_round("models")
        new = self.capture("models", heroes=heroes)
        for name in ("base_front.png", "base_door_front.png"):
            for f in (folder, new):
                (f / "evidence" / name).write_bytes(b"same")
        problems = "\n".join(self.prod.check("models")[0])
        self.assertIn("round 1: base_door_front.png", problems)
        self.assertNotIn("round 1: base_front.png", problems)

    def test_repeated_rechecks_point_to_the_next_round(self):
        folder = self.model_round(heroes=["base"])
        self.review("models", "KEEP | reference: ok\nKEEP | completeness: ok\nFIX | base: gap\n")
        for n in range(1, 4):
            self.assertFalse(any("rechecks in this round" in p for p in self.prod.check("models")[0]))
            (folder / f"reviews/reviewer-recheck{n}.md").write_text("FIX | base: gap\n")
        self.assertTrue(any("3 rechecks in this round" in p for p in self.prod.check("models")[0]))
        (folder / "reviews/reviewer-recheck4.md").write_text("KEEP | base: closed\n")
        self.assertEqual(self.prod.check("models")[0], [])

    def test_audit_packet_covers_the_group_and_summarizes_the_manifest(self):
        self.open_through_models()
        self.prod.enter("lookdev")
        with self.assertRaisesRegex(Refused, "not active|is pending|Enter it first"):
            self.prod.audit("rig")
        folder = self.capture("lookdev", heroes=["sedan"], frames=[1])
        objects = [{"name": f"GEO_{i}", "type": "MESH", "materials": ["wet"], "mesh": {"faces": i}} for i in range(3000)]
        (folder / "evidence/manifest.json").write_text(json.dumps({"camera": "CAM", "objects": objects}, indent=2))
        (folder / "evidence/sedan_crop.png").unlink()
        self.review("lookdev", gate=None)
        out = self.prod.audit("lookdev")
        packet = (folder / "audit.md").read_text()
        self.assertIn("Close the listed gaps", out)
        self.assertIn("Missing evidence: sedan_crop.png", packet)
        self.assertIn("## models: passed, round 1", packet)
        self.assertIn("## lookdev: active, round 1", packet)
        self.assertIn("objects: 3000 (3000 MESH)", packet)
        self.assertIn("KEEP | sedan: contact (reviewer.md)", packet)
        self.assertLess(len(packet), 6000)

    def test_sheets_tile_six_angles_per_changed_hero(self):
        if not shutil.which("ffmpeg"):
            self.skipTest("ffmpeg unavailable")
        self.second_models_round("KEEP | base: secure\nFIX | cover: gap\n")
        self.prod.plan("models", heroes=["base", "cover"], carry=["base"])
        evidence = self.round_folder("models") / "evidence"
        with self.assertRaisesRegex(Refused, "Capture cover_front.png"):
            self.prod.sheets("models")
        for view in stage.VIEWS:
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=gray:s=320x200", "-frames:v", "1",
                            str(evidence / f"cover_{view}.png")], check=True)
        self.prod.sheets("models")
        self.assertEqual(stage.png_size(evidence / "cover_sheet.png"), (2520, 1050))
        self.assertFalse((evidence / "base_sheet.png").exists())

    def test_models_plan_fixes_six_angles_and_wire_per_hero(self):
        self.prod.init()
        self.prod.enter("brief")
        self.prod.passed("brief", artist="a")
        self.run_stage("layout", artist="a", frames=[1])
        self.prod.enter("models")
        self.prod.plan("models", heroes=["sedan", "motel"], frames=[12])
        files = json.loads((self.round_folder("models") / "evidence/plan.json").read_text())["files"]
        for hero in ("sedan", "motel"):
            for view in stage.VIEWS + ("wire",):
                self.assertIn(f"{hero}_{view}.png", files)
        self.assertIn("manifest.json", files)

    def test_lookdev_and_rig_open_together_and_animation_waits_for_rig(self):
        self.open_through_models()
        status = self.prod.status()
        self.assertIn("can enter: lookdev, rig", status)
        with self.assertRaisesRegex(Refused, "Pass rig"):
            self.prod.enter("animation")

    def test_skipped_rig_lets_animation_follow_models(self):
        self.prod.init(skip=["rig"], reason="rigid props only")
        self.prod.enter("brief")
        self.prod.passed("brief", artist="a")
        self.run_stage("layout", artist="a", frames=[1])
        with self.assertRaisesRegex(Refused, "Pass models"):
            self.prod.enter("animation")
        self.run_stage("models", frames=[1], no_heroes=True)
        self.prod.enter("animation")

    def test_required_stages_cannot_be_skipped(self):
        with self.assertRaisesRegex(Refused, "Cannot skip"):
            self.prod.init(skip=["layout"], reason="x")
        with self.assertRaisesRegex(Refused, "reason"):
            self.prod.init(skip=["rig"])

    def test_reopen_marks_dependents_stale(self):
        self.open_through_models()
        self.run_stage("lookdev", frames=[1])
        self.run_stage("rig", heroes=["sedan"])
        out = self.prod.reopen("models", "wheel arch topology owned by Models")
        self.assertIn("Stale: lookdev, rig", out)
        state = self.prod.load()["stages"]
        self.assertEqual(state["layout"]["status"], "passed")
        self.assertEqual(state["models"]["status"], "stale")
        with self.assertRaisesRegex(Refused, "Pass models"):
            self.prod.enter("rig")
        self.prod.enter("models")
        self.assertEqual(self.prod.load()["stages"]["models"]["round"], 2)

    def test_lookdev_reopen_leaves_rig_valid(self):
        self.open_through_models()
        self.run_stage("lookdev", frames=[1])
        self.run_stage("rig", heroes=["sedan"])
        self.prod.reopen("lookdev", "roughness too low")
        self.assertEqual(self.prod.load()["stages"]["rig"]["status"], "passed")

    def test_only_repeat_minor_carries_after_two_rounds(self):
        self.open_through_models()
        self.prod.enter("lookdev")
        self.capture("lookdev")
        self.review("lookdev", REFERENCE_KEEP + "MINOR | trim: roughness")
        with self.assertRaisesRegex(Refused, "Open MINOR"):
            self.prod.passed("lookdev")
        self.prod.next_round("lookdev")
        folder = self.capture("lookdev")
        for path in (folder / "evidence").iterdir():
            if path.name != "plan.json":
                path.write_bytes(b"second capture")
        for issue in ("FIX | trim: broken", "NEEDS EVIDENCE | trim: hidden", "MINOR | other: seam"):
            self.review("lookdev", REFERENCE_KEEP + issue)
            with self.assertRaisesRegex(Refused, "Open"):
                self.prod.passed("lookdev")
        self.review("lookdev", REFERENCE_KEEP + "MINOR | trim: roughness")
        report = folder / "reviews/reviewer.md"
        other = report.with_name("motion-reviewer.md")
        report.rename(other)
        with self.assertRaisesRegex(Refused, "Open MINOR"):
            self.prod.passed("lookdev")
        other.rename(report)
        self.prod.passed("lookdev")
        self.assertIn("trim: roughness", self.prod.status())

    def test_two_rounds_escalate_to_artist(self):
        self.prod.init()
        self.prod.enter("brief")
        self.prod.passed("brief", artist="a")
        self.prod.enter("layout")
        self.prod.next_round("layout")
        with self.assertRaisesRegex(Refused, "Ask the artist"):
            self.prod.next_round("layout")
        self.assertEqual(self.prod.load()["stages"]["layout"]["status"], "escalated")
        with self.assertRaisesRegex(Refused, "artist decision"):
            self.prod.enter("layout")
        with self.assertRaisesRegex(Refused, "artist"):
            self.prod.decide("layout", "", "continue")
        self.prod.decide("layout", "artist: one more try", "continue")
        self.prod.next_round("layout")

    def test_only_the_artist_waives_and_waivers_clear_the_named_check(self):
        self.prod.init()
        self.prod.enter("brief")
        self.prod.passed("brief", artist="a")
        self.prod.enter("layout")
        self.capture("layout", frames=[1])
        self.review("layout", "KEEP | reference: brief frames\nKEEP | framing\nFIX | sign: unreadable\n")
        with self.assertRaisesRegex(Refused, "Only the artist"):
            self.prod.waive("layout", "sign: unreadable", "")
        self.prod.waive("layout", "sign: unreadable", "artist: sign is cut later")
        self.prod.passed("layout", artist="a")

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(stage.main(["init", root]), 0)
            self.assertEqual(stage.main(["enter", root, "models"]), 1)
            self.assertEqual(stage.main(["status", root]), 0)


def png(width=1280, height=720, flat=False):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = b"".join(b"\0" + bytes(width if flat else ((x * 7 + y) % 256 for x in range(width))) for y in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows, 1)) + chunk(b"IEND", b""))


class Floor(unittest.TestCase):
    """The look gate: a lit frame from Layout on, zones, real captures and 7/10 or an artist waiver."""

    FRAME = png(640, 360)
    LAYOUT = "KEEP | reference: whale at dawn\nKEEP | frame: 7/10, light and depth read\n"
    MODELS = ("KEEP | reference: whale\nKEEP | completeness: all cues read\nKEEP | frame: 8/10, matches\n"
              "KEEP | whale: 8.5/10, silhouette\nKEEP | hills: 7/10, ridges\n")

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.prod = Production(folder.name)
        self.prod.init(("rig", "animation"), "still")
        self.prod.enter("brief")
        self.prod.passed("brief", artist="artist: approved")

    def folder(self, name):
        return self.prod.round_dir(name, self.prod.load()["stages"][name]["round"])

    def fill(self, name, text, salt=b"", **plan):
        self.prod.plan(name, **plan)
        folder = self.folder(name)
        planned = json.loads((folder / "evidence/plan.json").read_text())
        carried = {f for files in planned.get("carried", {}).values() for f in files}
        for f in planned["files"]:
            if f in carried:
                continue
            data = self.FRAME + salt if f.endswith(".png") else b'{"objects":[]}' if f == "manifest.json" else b"x"
            (folder / "evidence" / f).write_bytes(data)
        (folder / "reviews/reviewer.md").write_text(text)
        (folder / "gatekeeper.md").write_text(PASS)
        return folder

    def layout(self):
        self.prod.enter("layout")
        folder = self.fill("layout", self.LAYOUT)
        self.prod.passed("layout", artist="artist: ok")
        return folder

    def models(self, text=MODELS, **plan):
        self.layout()
        self.prod.enter("models")
        return self.fill("models", text, heroes=["whale"], zones=["hills"], **plan)

    def refused(self, stage_name):
        return "\n".join(self.prod.check(stage_name)[0])

    def test_look_frame_is_planned_from_layout(self):
        files = json.loads((self.layout() / "evidence/plan.json").read_text())["files"]
        self.assertLessEqual({"look_frame.png", "reference_compare.png"}, set(files))
        self.prod.enter("models")
        folder = self.fill("models", self.MODELS, heroes=["whale"], zones=["hills"])
        files = json.loads((folder / "evidence/plan.json").read_text())["files"]
        self.assertLessEqual({"look_frame.png", "zone_hills.png"}, set(files))
        self.prod.passed("models")

    def test_the_worked_example_counts_its_files(self):
        self.layout()
        self.prod.enter("models")
        self.prod.plan("models", ["part_a", "part_b"], [1, 48], zones=["floor", "backdrop"])
        files = json.loads((self.folder("models") / "evidence/plan.json").read_text())["files"]
        self.assertIn(f"requires {len(files)} files", (ROOT / "docs/stages.md").read_text())

    def test_zones_are_named_or_declined(self):
        self.layout()
        self.prod.enter("models")
        for zones, none in (([], False), (["sky"], True), (["sky", "SKY"], False), (["whale"], False),
                            (["frame"], False), (["a/b"], False)):
            with self.subTest(zones=zones, none=none), self.assertRaises(Refused):
                self.prod.plan("models", ["whale"], zones=zones, no_zones=none)
        self.prod.plan("models", ["whale"], no_zones=True)
        self.prod.plan("models", ["whale"], zones=["sky"])

    def test_scores_below_the_floor_block_until_the_artist_waives(self):
        low = "hills: 5/10, smooth blobs"
        self.models(self.MODELS.replace("hills: 7/10, ridges", low))
        self.assertIn(f"Below 7/10: {low}", self.refused("models"))
        self.prod.waive("models", low, "artist: fine for a teaser")
        self.assertEqual(self.refused("models"), "")

    def test_required_subjects_need_a_decision_with_a_score(self):
        folder = self.models(self.MODELS.replace("8.5/10, ", "").replace("KEEP | hills: 7/10, ridges\n", ""))
        problems = self.refused("models")
        self.assertIn("Unscored: whale", problems)
        self.assertIn("Missing Reviewer decision: hills", problems)
        (folder / "reviews/reviewer-recheck1.md").write_text(
            "KEEP | whale: 8/10, silhouette\nKEEP | hills: 7/10, ridges\n")
        self.assertEqual(self.refused("models"), "")

    def test_lookdev_judges_light_and_materials(self):
        self.models()
        self.prod.passed("models")
        self.prod.enter("lookdev")
        text = "KEEP | reference: dawn\nKEEP | frame: 8/10, a\nKEEP | light: 8/10, b\nKEEP | sky: 9/10, c\n"
        folder = self.fill("lookdev", text, heroes=["whale"], zones=["sky"])
        self.assertEqual(self.refused("lookdev"), "Missing Reviewer decision: materials")
        (folder / "reviews/reviewer.md").write_text(text + "KEEP | materials: 7.5/10, d\n")
        self.assertEqual(self.refused("lookdev"), "")

    def test_placeholder_captures_are_refused(self):
        evidence = self.models() / "evidence"
        for name, data, why in (("look_frame.png", png(1, 1), "only 1x1"), ("look_frame.png", b"x", "not a PNG"),
                                ("zone_hills.png", png(640, 360, flat=True), "blank image"),
                                ("manifest.json", b"[]", "not a scene manifest")):
            with self.subTest(name=name, why=why):
                kept = (evidence / name).read_bytes()
                (evidence / name).write_bytes(data)
                self.assertIn(f"Unusable evidence: {name}, {why}", self.refused("models"))
                (evidence / name).write_bytes(kept)
        self.assertEqual(self.refused("models"), "")
        clip = evidence / "clip.mp4"
        clip.write_bytes(b"x" * 64)
        self.assertTrue(stage.media_problem(clip))
        clip.write_bytes(b"\0\0\0\x20ftypisom")
        self.assertFalse(stage.media_problem(clip))

    def test_weak_heroes_cannot_be_carried_and_waived_ones_can(self):
        low = "whale: 6/10, soft fins"
        self.models(self.MODELS.replace("whale: 8.5/10, silhouette", low))
        self.prod.next_round("models")
        with self.assertRaisesRegex(Refused, "below the floor"):
            self.prod.plan("models", ["whale"], zones=["hills"], carry=["whale"])
        state = self.prod.load()
        state["stages"]["models"]["waivers"].append({"round": 1, "check": low, "artist": "artist: ok"})
        self.prod.save(state)
        rest = self.MODELS.replace("KEEP | whale: 8.5/10, silhouette\n", "")
        self.fill("models", rest, salt=b"new", heroes=["whale"], zones=["hills"], carry=["whale"])
        self.assertEqual(self.refused("models"), "")

    def test_a_weak_zone_needs_a_new_crop_next_round(self):
        self.models(self.MODELS.replace("hills: 7/10", "hills: 5/10"))
        self.prod.next_round("models")
        self.fill("models", self.MODELS, heroes=["whale"], zones=["hills"])
        self.assertIn("Evidence copied unchanged from round 1: zone_hills.png", self.refused("models"))
        self.fill("models", self.MODELS, salt=b"new", heroes=["whale"], zones=["hills"])
        self.assertEqual(self.refused("models"), "")

    def test_rounds_planned_by_0_6_0_keep_their_rules(self):
        self.prod.enter("layout")
        with patch.object(stage, "FLOOR", 0):
            folder = self.fill("layout", REFERENCE_KEEP)
        self.assertNotIn("floor", json.loads((folder / "evidence/plan.json").read_text()))
        (folder / "evidence/camera.png").write_bytes(b"x")
        self.prod.passed("layout", artist="artist: ok")

    def test_finish_plans_the_graded_frame_and_scene_facts(self):
        self.models()
        self.prod.passed("models")
        self.prod.enter("lookdev")
        self.fill("lookdev", "KEEP | reference: dawn\nKEEP | frame: 8/10, a\nKEEP | light: 8/10, b\n"
                  "KEEP | materials: 8/10, c\n", no_zones=True)
        self.prod.passed("lookdev")
        self.prod.enter("finish")
        folder = self.fill("finish", "KEEP | reference: grade\nKEEP | frame: 6/10, muddy\n")
        files = json.loads((folder / "evidence/plan.json").read_text())["files"]
        self.assertLessEqual({"look_frame.png", "manifest.json"}, set(files))
        self.assertIn("Below 7/10: frame", self.refused("finish"))


class Manifest(unittest.TestCase):
    def test_reads_scene_without_writes(self):
        mat = SimpleNamespace(name="Paint")
        mesh = SimpleNamespace(vertices=[0] * 8, polygons=[0] * 6, uv_layers=[0])
        cube = SimpleNamespace(
            name="Sedan", type="MESH", hide_render=False, users_collection=[SimpleNamespace(name="Cars")],
            dimensions=(4.5, 1.8, 1.4), material_slots=[SimpleNamespace(material=mat), SimpleNamespace(material=None)],
            modifiers=[SimpleNamespace(type="SUBSURF", name="Smooth")], parent=None, animation_data=None,
            data=mesh, vertex_groups=[])
        bone = SimpleNamespace(constraints=[SimpleNamespace(type="LIMIT_ROTATION")])
        rig = SimpleNamespace(
            name="Driver_rig", type="ARMATURE", hide_render=True, users_collection=[], dimensions=(1, 1, 2),
            material_slots=[], modifiers=[], parent=None,
            animation_data=SimpleNamespace(action=SimpleNamespace(name="Steer")),
            data=SimpleNamespace(bones=[0, 0]), pose=SimpleNamespace(bones=[bone, SimpleNamespace(constraints=[])]))
        scene = SimpleNamespace(
            name="SH010", objects=[cube, rig], camera=SimpleNamespace(name="CAM"), frame_start=1, frame_end=96,
            render=SimpleNamespace(engine="CYCLES", resolution_x=1920, resolution_y=1080,
                                   resolution_percentage=100, fps=24, fps_base=1.0),
            display_settings=SimpleNamespace(display_device="sRGB"),
            view_settings=SimpleNamespace(view_transform="AgX", look="None", exposure=0.5, gamma=1.0))
        hidden = SimpleNamespace(**{**vars(cube), "name": "Backup"})
        scene.objects.append(hidden)
        layer = lambda objects, children=(), hide=False, exclude=False: SimpleNamespace(
            exclude=exclude, children=children, collection=SimpleNamespace(objects=objects, hide_render=hide))
        for switch in ({"hide": True}, {"exclude": True}):
            scene.view_layers = [SimpleNamespace(use=True, layer_collection=layer(
                [cube, rig], [layer([], [layer([hidden])], **switch)]))]
            self.assertEqual(manifest.render_visible(scene), {"Sedan"})
        data = manifest.scene_manifest(scene)
        self.assertEqual([o["visible_render"] for o in data["objects"]], [True, False, False])
        self.assertEqual((data["display"], data["look"], data["exposure"]), ("sRGB", "None", 0.5))
        self.assertEqual(data["fps"], 24)
        sedan, driver, _ = data["objects"]
        self.assertEqual(sedan["materials"], ["Paint"])
        self.assertEqual(sedan["mesh"], {"vertices": 8, "faces": 6, "uv_layers": 1})
        self.assertEqual(driver["limited_bones"], 1)
        self.assertEqual(driver["action"], "Steer")
        json.dumps(data)


class Agents(unittest.TestCase):
    def test_every_role_matches_across_clients(self):
        agents = ROOT / "agents"
        tomls = sorted(agents.glob("*.toml"))
        self.assertEqual(len(tomls), len(list(agents.glob("*.md"))))
        for toml in tomls:
            with self.subTest(role=toml.stem):
                codex = tomllib.loads(toml.read_text())
                _, header, brief = (agents / (toml.stem.replace("_", "-") + ".md")).read_text().split("---", 2)
                claude = yaml.safe_load(header)
                self.assertEqual(codex["name"], toml.stem)
                self.assertEqual(claude["name"], toml.stem.replace("_", "-"))
                self.assertEqual(codex["description"], claude["description"])
                self.assertEqual(codex["developer_instructions"].strip(), brief.strip())
                self.assertTrue(codex["model"] and codex["model_reasoning_effort"])
                self.assertTrue(claude["model"] and claude["effort"])

    def test_gatekeeper_profiles_match_and_stay_read_only(self):
        agents = ROOT / "agents"
        codex = tomllib.loads((agents / "cgpilot_gatekeeper.toml").read_text())
        _, header, brief = (agents / "cgpilot-gatekeeper.md").read_text().split("---", 2)
        claude = yaml.safe_load(header)
        self.assertEqual(codex["sandbox_mode"], "read-only")
        self.assertEqual(codex["description"], claude["description"])
        self.assertEqual(codex["developer_instructions"].strip(), brief.strip())
        self.assertLessEqual({t.strip() for t in claude["tools"].split(",")}, {"Read", "Glob", "Grep"})
        self.assertIn("VERDICT | PASS", brief)

    def test_reviewers_emit_lines_the_gate_reads(self):
        for name in ("cgpilot-reviewer.md", "cgpilot-motion-reviewer.md",
                     "cgpilot_reviewer.toml", "cgpilot_motion_reviewer.toml"):
            text = (ROOT / "agents" / name).read_text()
            for example in re.findall(r"`((?:KEEP|FIX|NEEDS EVIDENCE) \| [^`]+)`", text):
                self.assertTrue(stage.DECISION.search(example), (name, example))
            self.assertIn("NEEDS EVIDENCE |", text, name)
        for name in ("cgpilot_reviewer.toml", "cgpilot_motion_reviewer.toml", "cgpilot_scout.toml"):
            self.assertEqual(tomllib.loads((ROOT / "agents" / name).read_text())["sandbox_mode"], "read-only")

    def test_codex_helpers_cannot_reach_the_scene_another_way(self):
        # sandbox_mode covers files only. Desktop control and image generation bypass it,
        # and a generated image would pass for evidence.
        for path in sorted((ROOT / "agents").glob("*.toml")):
            with self.subTest(role=path.stem):
                features = tomllib.loads(path.read_text()).get("features", {})
                for key in ("computer_use", "image_generation", "apps", "plugins", "memories"):
                    self.assertIs(features.get(key), False, key)
                if "scout" not in path.stem:
                    self.assertIs(features.get("browser_use"), False)
                if "reviewer" in path.stem:
                    self.assertIs(features.get("shell_tool"), False)

    def test_every_role_states_who_it_is(self):
        for path in sorted((ROOT / "agents").glob("*.md")):
            body = path.read_text().split("---", 2)[2].strip()
            self.assertTrue(body.startswith("You are cgPilot "), path.name)


class Docs(unittest.TestCase):
    def test_behavior_checks_are_well_formed(self):
        entries = yaml.safe_load((ROOT / "tests/behavior.yaml").read_text())
        ids = [e["id"] for e in entries]
        self.assertEqual(len(ids), len(set(ids)))
        for e in entries:
            with self.subTest(id=e["id"]):
                self.assertTrue(e.get("prompt") or e.get("setup"))
                self.assertTrue(e["expect"].strip())

    def test_relative_anchors_exist(self):
        def slugs(doc):
            found = set()
            for title in re.findall(r"^#+ (.+)$", doc.read_text(), re.M):
                found.add(re.sub(r"[^\w\- ]", "", title.strip().lower()).replace(" ", "-"))
            return found
        for doc in ROOT.rglob("*.md"):
            if ".git" in doc.parts:
                continue
            text = doc.read_text()
            links = re.findall(r"\]\(([^ )]*)#([^ )]+)\)", text) + re.findall(r'href="([^"#]*)#([^"]+)"', text)
            for target, anchor in links:
                if target.startswith("http"):
                    continue
                path = (doc.parent / target).resolve() if target else doc
                if path.suffix != ".md":
                    continue
                with self.subTest(doc=str(doc.relative_to(ROOT)), link=f"{target}#{anchor}"):
                    self.assertIn(anchor, slugs(path))


if __name__ == "__main__":
    unittest.main()
