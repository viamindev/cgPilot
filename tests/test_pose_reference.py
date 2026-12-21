import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/cgpilot/scripts"))
import pose_reference as pose


class PoseReference(unittest.TestCase):
    def test_crop_and_occlusion_in_original_pixels(self):
        point = SimpleNamespace(x=.25, y=.5, visibility=.8, presence=.9)
        points = [point]*33
        points[15] = SimpleNamespace(x=.5, y=.5, visibility=.1, presence=.9)
        result = pose.joints(points, (40, 20, 200, 300), .5)
        self.assertEqual(result["right_wrist"][:2], [90, 170])
        self.assertIsNone(result["left_wrist"])
        self.assertIsNone(pose.joints([], (0, 0, 1, 1), .5)["left_ankle"])

    def test_presentation_times_preserve_gaps(self):
        self.assertEqual(list(pose.timeline([2, 2.033, 2.098])), [0, 33, 98])
        for bad in ([2, 2], [1, None], [0, .0001], [1, .9]):
            with self.assertRaises(ValueError):
                list(pose.timeline(bad))

    def test_compare_without_bridging_missing_joints(self):
        from motion_check import compare_tracks
        frames = [{"ms": t, "joints": {"hand": p, "arm": [10, 20, .9]}}
                  for t, p in [(0, [11, 20, .7]), (33, [12, 21, .9]), (67, None),
                               (100, [12, 21, .9]), (133, [11, 20, .7])]]
        spans = list(pose.tracks(frames, "hand", "arm"))
        self.assertEqual([start for start, _ in spans], [0, 3])
        self.assertEqual(compare_tracks([(1, 0, 0), (2, 1, 0)], spans[0][1])["rms"], 0)

    def test_cli_preserves_existing_output(self):
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            out = Path(root) / "data.json"
            out.write_text("original")
            with self.assertRaises(FileExistsError):
                pose.main(["clip.mp4", "model.task", str(out)])
            self.assertEqual(out.read_text(), "original")

    def test_optional_smoothing_preserves_raw_data_and_gaps(self):
        frames = [{"ms": t, "joints": {"hand": [x, 0, .8] if x is not None else None}}
                  for t, x in enumerate([0, 4, 0, None, 6, 8, 10])]
        clean = pose.smooth(frames)
        self.assertEqual(clean[1]["joints"]["hand"][0], 2)
        self.assertEqual(frames[1]["joints"]["hand"][0], 4)
        self.assertEqual(clean[2:5], frames[2:5])
        frames[2]["ms"] = 20
        self.assertEqual(pose.smooth(frames)[1], frames[1])

    def test_halpe26_model_preserves_sides_crop_and_native_scores(self):
        points = [(i, i*2) for i in range(26)]
        scores = [1.01]*26
        scores[9] = .05
        points[15] = (-2, 20)
        points[14] = (float("nan"), 37)
        result = pose.halpe_joints(points, scores, (120, 45, 80, 80), .5)
        self.assertEqual(result["right_wrist"], [130, 65, 1.01])
        self.assertEqual(result["left_heel"][:2], [144, 93])
        self.assertEqual(result["right_toe"][:2], [141, 87])
        for name in ("left_wrist", "left_ankle", "right_knee"):
            self.assertIsNone(result[name])
        with self.assertRaises(ValueError):
            pose.halpe_joints(points[:17], scores[:17], (0, 0, 80, 80), .5)

    def test_profile_timing_is_directional_and_never_bridges_an_occlusion(self):
        frames = [{"ms": i*50, "joints": {
            "right_hip": [i, 0, 1], "right_heel": [i+x, 2, 1], "right_toe": [i+x+1, 2, 1]}}
            for i, x in enumerate([0, 2, 5, 2, 0, -2, -5, -2, 0])]
        def cues(direction):
            return [(c["marker"], c["index"], c["ms"]) for c in pose.gait_cues(frames, direction, 400)]
        self.assertEqual(cues("right"), [("heel", 2, 100), ("toe", 6, 300)])
        for frame in frames:
            for point in frame["joints"].values():
                point[0] *= -1
        self.assertEqual(cues("left"), [("heel", 2, 100), ("toe", 6, 300)])
        frames[1]["joints"]["right_heel"] = None
        self.assertEqual(cues("left"), [("toe", 6, 300)])
        frames[6]["ms"] += 500
        with self.assertRaises(ValueError):
            cues("left")

    def test_unexpected_repeated_heel_cues_stay_visible_for_inspection(self):
        frames = [{"ms": i*50, "joints": {"left_hip": [5, 0, 1], "left_heel": [5+x, 0, 1]}}
                  for i, x in enumerate([0, 1, 4, 1, 0, 2, 5, 2, 0])]
        cues = pose.gait_cues(frames, "right", 400)
        self.assertEqual([c["index"] for c in cues], [2, 6])
        self.assertTrue(all(c.get("check_spacing") for c in cues))
        frames[4]["joints"]["left_heel"] = None
        self.assertFalse(pose.gait_cues(frames, "right", 400))

    def test_timing_marks_near_repeats_between_movements_without_dropping_frames(self):
        frames = [{"ms":i*40, "joints":{}} for i in range(10)]
        self.assertEqual(pose.cadence_flags(frames, [3, 5, 4, .06, 3, 4, 6, 5, 3]), [4])
        self.assertEqual(pose.cadence_flags(frames, [0]*9), [])
        self.assertEqual(pose.cadence_flags(frames, [40]*4+[2]+[40]*4), [])
        self.assertEqual([r["ms"] for r in frames], list(range(0,400,40)))

    def test_regular_frame_doubling_is_visible_even_when_half_the_pairs_repeat(self):
        frames = [{"ms":i*40, "joints":{}} for i in range(12)]
        changes = [.01, 4, .02, 5, .01, 3, .01, 4, .01, 3, .02]
        self.assertEqual(pose.cadence_flags(frames, changes), [1, 3, 5, 7, 9, 11])
        self.assertEqual(pose.cadence_flags(frames, [.01]*11), [])
