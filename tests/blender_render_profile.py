"""In Blender, use factory startup in background mode. Never load a production file."""
from pathlib import Path
import sys
import unittest

import bpy

if bpy.data.filepath or not bpy.app.background:
    raise RuntimeError("Run these tests in a fresh background session without a .blend file.")

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/cgpilot/scripts"))
import cycles_profile


class RenderProfile(unittest.TestCase):
    def scene(self, name):
        scene = bpy.data.scenes.new(name)
        self.addCleanup(bpy.data.scenes.remove, scene)
        scene.render.engine = "CYCLES"
        return scene

    def test_different_shots_reach_the_same_balanced_quality(self):
        for name, samples in (("Interior", 12), ("Exterior", 512)):
            with self.subTest(shot=name):
                shot = self.scene(name)
                c = shot.cycles
                c.samples = samples
                c.use_adaptive_sampling = False
                c.use_denoising = False
                c.denoising_prefilter = "FAST"
                c.denoising_input_passes = "RGB"
                shot.render.use_persistent_data = True
                before = cycles_profile.audit(shot)
                self.assertEqual(before["cycles.samples"], (samples, 64))
                self.assertEqual(c.samples, samples)
                self.assertEqual(cycles_profile.apply(shot, status="editable"), before)
                self.assertEqual(c.samples, 64)
                self.assertTrue(c.use_adaptive_sampling)
                self.assertEqual(c.adaptive_min_samples, 8)
                self.assertAlmostEqual(c.adaptive_threshold, 0.02)
                self.assertTrue(c.use_denoising)
                self.assertEqual(c.denoiser, "OPENIMAGEDENOISE")
                self.assertEqual(c.denoising_prefilter, "ACCURATE")
                self.assertEqual(c.denoising_input_passes, "RGB_ALBEDO_NORMAL")
                self.assertEqual(c.tile_size, 512)
                self.assertFalse(shot.render.use_persistent_data)

    def test_locked_or_unconfirmed_shot_can_only_be_audited(self):
        shot = self.scene("Approved")
        shot.cycles.samples = 128
        for status in ("locked", "unconfirmed", "", None):
            with self.subTest(status=status):
                with self.assertRaises(PermissionError):
                    cycles_profile.apply(shot, status=status)
                self.assertEqual(shot.cycles.samples, 128)
        shot["cgpilot_locked"] = True
        with self.assertRaises(PermissionError):
            cycles_profile.apply(shot, status="editable")
        self.assertEqual(cycles_profile.audit(shot)["cycles.samples"], (128, 64))
        self.assertEqual(bpy.data.filepath, "")

    def test_repeat_is_empty_and_preserves_shot_and_output(self):
        shot = self.scene("Tracked")
        # Use the factory camera and light without touching their original scene.
        shot.camera = next(o for o in bpy.data.objects if o.type == "CAMERA")
        light = next(o for o in bpy.data.objects if o.type == "LIGHT")
        for obj in (shot.camera, light):
            shot.collection.objects.link(obj)
        shot.frame_start, shot.frame_end, shot.frame_current = 11, 126, 28
        r = shot.render
        r.fps = 25
        r.filepath = "//../../Renders/SH030/Passes/v004/SH030_####"
        r.resolution_x, r.resolution_y = 1920, 800
        if hasattr(r.image_settings, "media_type"):
            r.image_settings.media_type = "MULTI_LAYER_IMAGE"
        r.image_settings.file_format = "OPEN_EXR_MULTILAYER"
        r.use_motion_blur = True
        r.use_overwrite = False
        layer = shot.view_layers[0]
        layer.use_pass_vector = True
        layer.use_pass_z = True
        layer.use_pass_cryptomatte_object = True
        shot.cycles.transparent_max_bounces = 18
        shot.cycles.device = "GPU"

        def state():
            return (shot.camera, shot.camera.data.lens, shot.camera.matrix_world.copy(),
                    light.data.energy, light.matrix_world.copy(), shot.frame_start, shot.frame_end,
                    shot.frame_current, r.fps, r.filepath, r.resolution_x, r.resolution_y,
                    r.image_settings.file_format, r.use_motion_blur, r.use_overwrite,
                    layer.use_pass_vector, layer.use_pass_z, layer.use_pass_cryptomatte_object,
                    shot.cycles.transparent_max_bounces, shot.cycles.device,
                    shot.view_settings.view_transform, r.threads_mode, r.threads, bpy.data.filepath)

        before = state()
        cycles_profile.apply(shot, status="editable")
        self.assertEqual(state(), before)
        self.assertEqual(cycles_profile.audit(shot), {})
        self.assertEqual(cycles_profile.apply(shot, status="editable"), {})
        self.assertEqual(state(), before)

    def test_lower_resource_budget_keeps_the_same_quality(self):
        shot = self.scene("Small workstation")
        shot.cycles.device = "GPU"
        shot.cycles.denoising_use_gpu = True
        shot.render.threads_mode = "AUTO"
        changes = cycles_profile.audit(shot, constrained=True)
        self.assertEqual(changes["cycles.device"], ("GPU", "CPU"))
        self.assertEqual(shot.cycles.device, "GPU")
        cycles_profile.apply(shot, status="editable", constrained=True)
        self.assertEqual(shot.cycles.device, "CPU")
        self.assertFalse(shot.cycles.denoising_use_gpu)
        self.assertEqual(shot.render.threads_mode, "FIXED")
        self.assertIn(shot.render.threads, (1, 2))
        self.assertEqual(cycles_profile.audit(shot), {})
        self.assertEqual(cycles_profile.audit(shot, constrained=True), {})

    def test_a_different_engine_cannot_receive_cycles_settings(self):
        shot = self.scene("Raster")
        shot.render.engine = "BLENDER_WORKBENCH"
        shot.cycles.samples = 32
        with self.assertRaisesRegex(ValueError, "CYCLES"):
            cycles_profile.apply(shot, status="editable")
        self.assertEqual(shot.cycles.samples, 32)
        self.assertEqual(shot.render.engine, "BLENDER_WORKBENCH")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(RenderProfile)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise RuntimeError("Blender profile checks failed.")
