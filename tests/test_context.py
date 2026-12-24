import subprocess
import sys
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/cgpilot"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))


def read_guide(*topics):
    return subprocess.run([sys.executable, "-B", SCRIPTS / "guide.py", *topics],
                          capture_output=True, encoding="utf-8")


class Guide(unittest.TestCase):
    def test_selects_sections_with_scope_and_nested_guidance(self):
        result = read_guide("production#weight-and-inertia", "team#motion-review", "team#motion-review")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("### Estimate mass and rotation", result.stdout)
        self.assertIn("Helpers work read-only", result.stdout)
        self.assertEqual(result.stdout.count("## Motion review\n"), 1)
        self.assertNotIn("## Skin weights", result.stdout)
        self.assertNotIn("## Gatekeeper", result.stdout)

    def test_walking_is_independent_of_grips_and_validation(self):
        for topic in ("production#walking", "motion/locomotion#walking"):
            result = read_guide(topic)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("toe-off", result.stdout)
            self.assertNotIn("Hands and loaded actions", result.stdout)
            self.assertNotIn("dynamics.json", result.stdout)

    def test_motion_topics_resolve_independently(self):
        import guide
        for focus, topic in guide.FOCUS.items():
            with self.subTest(focus=focus):
                self.assertEqual(guide.select(["motion/" + topic]).count("\n## "), 1)
        self.assertIn("thumb opposition", guide.select(["production#hands-and-loaded-actions"]))

    def test_accepts_links_as_written(self):
        self.assertEqual(read_guide("references/blender.md#connect").stdout, read_guide("blender#connect").stdout)
        self.assertIn("## Connect", read_guide("references/blender.md#connect").stdout)

    def test_bad_request_never_returns_partial_guidance(self):
        for topic in ("../SKILL#route", "team#missing", "team"):
            result = read_guide("team#gatekeeper", topic)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertIn(topic, result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_nested_link_includes_parent_constraints(self):
        result = read_guide("craft#effectcraft")
        self.assertIn("## Compositing and editing", result.stdout)
        self.assertIn("### EffectCraft", result.stdout)
        self.assertNotIn("## SoundCraft", result.stdout)


class Checks(unittest.TestCase):
    def test_only_deformation_weights_in_selected_vertices(self):
        import preflight
        issues = preflight.weights({1: [0.25, 0.75], 2: [], 3: [-0.1, 1.1],
                                    4: [float("nan")], 5: [0.98]})
        self.assertEqual(set(issues), {2, 3, 4, 5})

    def test_measured_clearance_and_local_limits_are_inclusive(self):
        import preflight
        issues = preflight.ranges({"hinge": 90, "gap": -0.02, "angle": 91, "unknown": float("nan")},
                                  {"hinge": (0, 90), "gap": (-0.01, 1), "angle": (0, 90),
                                   "unknown": (0, 1), "other": (0, 1)})
        self.assertEqual(set(issues), {"gap", "angle", "unknown", "other"})

    def test_map_dimensions_pass_channels_and_sequence_gaps(self):
        import preflight
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder:
            frames = [Path(folder) / f"{n:04}.exr" for n in range(3)]
            frames[0].write_bytes(b"presence only")
            frames[1].touch()
            self.assertEqual(preflight.missing_files(frames), frames[1:])
        self.assertEqual(preflight.maps({"a": (2048, 512), "b": (2048, 1024)},
                                        {"a": (1024, 1024), "b": (1024, 1024), "c": (1, 1)}),
                         ["a", "c"])
        self.assertEqual(preflight.channels({"R": "FLOAT", "G": "HALF", "Z": "FLOAT", "ViewLayer.Depth.Z": "FLOAT",
                                             "ViewLayer.Vector.X": "HALF", "ViewLayer.Denoising Normal.X": "FLOAT",
                                             "Composition.R": "FLOAT", "ViewLayer.CryptoObject00.r": "FLOAT",
                                             "ViewLayer.CryptoObject01.r": "HALF"}, ["R", "V"]),
                         {"R": "FLOAT", "Composition.R": "FLOAT", "ViewLayer.CryptoObject01.r": "HALF", "V": "missing"})

    def test_selected_triangle_contacts_include_coplanar_and_edge_cases(self):
        from preflight import overlaps
        face = [(0, 0, 0), (2, 0, 0), (0, 2, 0)]
        self.assertTrue(overlaps(face, [(1, 0, -1), (1, 0, 1), (1, 1, 1)]))
        self.assertTrue(overlaps(face, [(2, 0, 0), (3, 0, 0), (2, 1, 0)]))
        self.assertFalse(overlaps(face, [(1.5, 1, 0), (2, 1, 0), (1.5, 2, 0)]))
        self.assertFalse(overlaps(face, [(0, 0, 1), (1, 0, 1), (0, 1, 1)]))
        with self.assertRaises(ValueError):
            overlaps(face, [(0, 0, 0)] * 3)
