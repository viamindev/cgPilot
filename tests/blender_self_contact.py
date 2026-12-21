"""Integration checks with factory startup. Never save a file or run in a working scene."""
import json
import sys
import unittest
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/cgpilot/scripts"))
import self_contact


def triangle_mesh(name, vertices, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


class Contacts(unittest.TestCase):
    def setUp(self):
        self.scene = bpy.context.scene
        self.scene.frame_start, self.scene.frame_end = 3, 5
        self.scene.frame_set(4, subframe=.25)

    def test_same_mesh_with_an_animated_modifier_and_separate_bone_regions(self):
        # Both patches share a material. The seam between the first two faces is intentional.
        outfit = triangle_mesh("Outfit", [(0, 0, 0), (2, 0, 0), (2, 2, 0), (0, 2, 0),
                                         (.35, .2, 1), (.35, 1.5, 1), (.35, .2, 1.5)],
                               [(0, 1, 2), (0, 2, 3), (4, 5, 6)])
        arm = bpy.data.objects.new("Rig", bpy.data.armatures.new("Bones"))
        self.scene.collection.objects.link(arm)
        bpy.context.view_layer.objects.active = arm
        arm.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        for i, label in enumerate(["Chest", "Leg"]):
            bone = arm.data.edit_bones.new(label)
            bone.head, bone.tail = (0, i, 0), (0, i+1, 0)
            outfit.vertex_groups.new(name=label).add(list(range(4)) if not i else [4, 5, 6], 1, "REPLACE")
        bpy.ops.object.mode_set(mode="OBJECT")
        outfit.modifiers.new("Skin", "ARMATURE").object = arm
        bone = arm.pose.bones["Leg"]
        for frame, z in [(3, 0), (4, -1.25), (5, 0)]:
            bone.location.z = z
            bone.keyframe_insert("location", frame=frame)
        scan = self_contact.scan(self.scene)
        self.assertIn(outfit.name, scan["meshes"])
        self.assertEqual(scan["samples"], 3)
        hit, = scan["intervals"]
        self.assertEqual({hit["a"][2], hit["b"][2]}, {"Leg", "Chest"})
        self.assertEqual((hit["first"], hit["last"], hit["peak"]), (4, 4, 4))
        self.assertEqual((self.scene.frame_current, self.scene.frame_subframe), (4, .25))
        self.assertEqual(len(outfit.data.vertices), 7)
        self_contact.validate(json.loads(json.dumps(scan)), [outfit.name])

    def test_separate_objects_world_space_between_frames_and_restoration(self):
        a = triangle_mesh("A", [(0, 0, 0), (2, 0, 0), (0, 2, 0)], [(0, 1, 2)])
        b = triangle_mesh("B", [(.5, .2, -.1), (.5, .7, .1), (.5, .7, -.1)], [(0, 1, 2)])
        a.location.x = b.location.x = 7
        b.scale = (1, .5, 2)
        for t, z in [(3, 1), (4, -1), (5, 1)]:
            b.location.z = z
            b.keyframe_insert("location", frame=t)
        for fc in b.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for key in fc.keyframe_points:
                key.interpolation = 'LINEAR'
        self.assertEqual(self_contact.scan(self.scene, objects=[a, b])["intervals"], [])
        detail = self_contact.scan(self.scene, objects=[a, b], substeps=2)
        self.assertEqual([(h["first"], h["last"]) for h in detail["intervals"]], [(3.5, 3.5), (4.5, 4.5)])
        self.assertEqual(detail["samples"], 5)
        b.location.x = 12
        b.animation_data_clear()
        b.location.z = 0
        self.assertEqual(self_contact.scan(self.scene, objects=[a, b])["intervals"], [])
        empty = triangle_mesh("Empty", [], [])
        with self.assertRaises(ValueError):
            self_contact.scan(self.scene, objects=[a, empty])
        self.assertEqual((self.scene.frame_current, self.scene.frame_subframe), (4, .25))
        for bad in [[], [a, a], [bpy.context.scene.camera]]:
            with self.assertRaises(ValueError):
                self_contact.scan(self.scene, objects=bad)


if __name__ == "__main__":
    if bpy.data.filepath or not bpy.app.background:
        raise RuntimeError("Run only in a fresh background session")
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Contacts))
    if not result.wasSuccessful():
        raise RuntimeError("Self-contact regression")
