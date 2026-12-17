"""Synthetic assemblies and isolated, uniformly sampled motion events."""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/cgpilot/scripts"))

from motion_check import mass_properties, response


class MassProperties(unittest.TestCase):
    def test_shell_and_payload(self):
        # Two square metres of sheet, 1 mm thick. The air inside is excluded.
        parts = [
            dict(volume_m3=2 * .001, density_kg_m3=1000, center_m=(0, 0, 0)),
            dict(mass_kg=6, center_m=(0, 0, 2)),
        ]
        load = mass_properties(parts, gravity_m_s2=9.81)
        self.assertEqual(load["mass_kg"], 8)
        self.assertAlmostEqual(load["weight_n"], 78.48)
        self.assertEqual(load["center_m"], (0, 0, 1.5))
        self.assertIsNone(load["inertia_kg_m2"])
        self.assertEqual(mass_properties(parts, gravity_m_s2=0)["weight_n"], 0)

    def test_inertia_about_displaced_axis_includes_intrinsic_moments(self):
        parts = [
            dict(mass_kg=2, center_m=(4, 6, 8), central_inertia_kg_m2=.4),
            dict(mass_kg=1, center_m=(1, 2, 0), central_inertia_kg_m2=.1),
        ]
        load = mass_properties(parts, gravity_m_s2=1.62, pivot_m=(1, 2, 3), axis=(0, 0, -2))
        # Perpendicular distances are 5 m and 0 m, regardless of height.
        self.assertAlmostEqual(load["inertia_kg_m2"], 50.5)
        self.assertAlmostEqual(load["weight_n"], 4.86)

    def test_move_payload_along_or_across_a_tilted_axis(self):
        def moment(center):
            part = dict(mass_kg=3, center_m=center, central_inertia_kg_m2=.2)
            return mass_properties([part], gravity_m_s2=0, pivot_m=(1, 1, 0),
                                   axis=(1, 1, 0))["inertia_kg_m2"]

        self.assertAlmostEqual(moment((4, 4, 0)), .2)
        self.assertAlmostEqual(moment((4, 4, 2)), 12.2)

    def test_unknown_distribution_stays_unknown(self):
        parts = [dict(mass_kg=2)]
        self.assertIsNone(mass_properties(parts, gravity_m_s2=9.81)["center_m"])
        parts[0]["center_m"] = (1, 0, 0)
        load = mass_properties(parts, gravity_m_s2=9.81, pivot_m=(0, 0, 0), axis=(0, 1, 0))
        self.assertEqual(load["offset_inertia_kg_m2"], 2)
        self.assertIsNone(load["inertia_kg_m2"])

    def test_unusable_estimates(self):
        for parts in ([], [{}], [dict(mass_kg=-1)], [dict(mass_kg=math.nan)],
                      [dict(volume_m3=.01)], [dict(mass_kg=1, density_kg_m3=2, volume_m3=3)],
                      [dict(mass_kg=2, center_m=(1, 0))], [dict(mass_kg=2, central_inertia_kg_m2=-1)]):
            with self.subTest(parts=parts), self.assertRaises(ValueError):
                mass_properties(parts, gravity_m_s2=9.81)
        for extra in (dict(axis=(1, 0, 0)), dict(pivot_m=(0, 0, 0), axis=(0, 0, 0))):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                mass_properties([dict(mass_kg=1, center_m=(1, 0, 0))], gravity_m_s2=9.81, **extra)
        with self.assertRaises(ValueError):
            mass_properties([dict(mass_kg=1)], gravity_m_s2=9.81, pivot_m=(0, 0, 0), axis=(1, 0, 0))


class Response(unittest.TestCase):
    def test_off_center_support_and_compliant_end(self):
        # One vertical impulse at sample 2. Response peaks two samples later.
        mount = [0, 0, 0, .01, .02, .03, .04, .05]
        tip = [.20, .20, .20, .197, .19, .201, .20, .20]
        for fps in (24, 48):
            event = response(mount, tip, fps=fps)
            self.assertAlmostEqual(event["acceleration_m_s2"], .01 * fps**2)
            self.assertAlmostEqual(event["peak_offset_m"], -.01)
            self.assertAlmostEqual(event["peak_gap_s"], 2 / fps)
            self.assertAlmostEqual(event["end_offset_m"], 0)
        self.assertIsNone(response([0] * len(mount), tip, fps=24)["peak_gap_s"])

    def test_return_through_rest_can_still_be_moving(self):
        event = response([0, 0, 0, -.01, -.02], [0, 0, .01, .004, 0], fps=25)
        self.assertAlmostEqual(event["acceleration_m_s2"], -6.25)
        self.assertEqual(event["peak_gap_s"], 0)
        self.assertEqual(event["end_offset_m"], 0)
        self.assertAlmostEqual(event["end_velocity_m_s"], -.1)

    def test_anticipation_keeps_its_sign(self):
        event = response([0, 0, 0, 0, .02], [0, .01, .02, .01, 0], fps=25)
        self.assertAlmostEqual(event["peak_gap_s"], -.04)

    def test_same_event_sampled_at_different_rates(self):
        for fps in (24, 60):
            times = [i / fps for i in range(fps + 1)]
            travel = [max(0., t - .25) for t in times]
            free = [-.02 * math.sin(2 * math.pi * (t - .25))**2 if .25 < t < .75 else 0.
                    for t in times]
            event = response(travel, free, fps=fps)
            self.assertAlmostEqual(event["peak_gap_s"], .25)
            self.assertAlmostEqual(event["peak_offset_m"], -.02)

    def test_rigid_attachment_and_uniform_travel_have_no_measurable_delay(self):
        rigid = response([0, 0, .01, .02], [.2] * 4, fps=24)
        self.assertGreater(rigid["acceleration_m_s2"], 0)
        self.assertEqual(rigid["peak_offset_m"], 0)
        self.assertIsNone(rigid["peak_gap_s"])
        steady = response([0, .1, .2, .3], [0, 0, .01, .01], fps=24)
        self.assertIsNone(steady["peak_gap_s"])
        self.assertEqual(steady["end_offset_m"], .01)

    def test_bad_trace(self):
        for first, second, rate in [([1], [1], 24), ([0, 0, 1], [0, 1], 24),
                                    ([0, 1, 2], [0, math.inf, 0], 24), ([0] * 3, [0] * 3, 0)]:
            with self.subTest(rate=rate), self.assertRaises(ValueError):
                response(first, second, fps=rate)
