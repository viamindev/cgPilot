"""Compare host-provided native values without launching a DCC."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/cgpilot/scripts"))
from render_profile import compare


class Quality(unittest.TestCase):
    def test_project_quality_works_with_distinct_renderer_controls(self):
        for engine, key, value in (("Offline", "variance", 0.015), ("Real time", "warmup_frames", 12)):
            with self.subTest(engine=engine):
                baseline = {"renderer": engine, key: value, "filter": "approved"}
                shot = {"renderer": engine, key: 0, "filter": "approved", "camera": "Close"}
                self.assertEqual(compare(baseline, shot), {key: (0, value)})
                self.assertEqual(shot[key], 0)
                shot[key] = value
                self.assertEqual(compare(baseline, shot), {})
                self.assertEqual(shot["camera"], "Close")

    def test_preset_requires_matching_renderer_and_reports_unknown_controls(self):
        target = {"renderer": "A", "pixel_error": 0.02}
        for shot in ({"renderer": "B"}, {"pixel_error": 0.02}, {}):
            with self.assertRaises(ValueError):
                compare(target, shot)
        with self.assertRaises(ValueError):
            compare({}, {"renderer": "A"})
        self.assertEqual(compare(target, {"renderer": "A"}), {"pixel_error": (None, 0.02)})
        self.assertEqual(compare(target, {"renderer": "A", "pixel_error": 0.01999999955}), {})
