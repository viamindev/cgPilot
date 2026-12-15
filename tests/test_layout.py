"""New projects and existing scenes use the same review workflow."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/cgpilot/scripts"
sys.path.insert(0, str(SCRIPTS))
from project import Project


class Layout(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / "Blue Hour"

    def init(self, *args, success=True):
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "project.py"), "init", str(self.root), *args],
            text=True, capture_output=True, cwd=self.base)
        self.assertEqual(proc.returncode == 0, success, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)

    def test_minimal_project_and_repeatable_expansion(self):
        self.init()
        self.assertEqual(sorted(p.name for p in self.root.iterdir()),
                         ["Assets", "PROJECT.md", "Previews", "Scenes"])
        note = self.root / "PROJECT.md"
        self.assertIn("Scenes/", note.read_text())
        note.write_text(note.read_text() + "\nKeep the warm key.\n")
        master = self.root / "Scenes/blue-hour.ma"
        master.write_bytes(b"working scene")
        self.init("--include", "Assets/Textures", "References")
        self.assertTrue((self.root / "Assets/Textures").is_dir())
        self.assertTrue((self.root / "References").is_dir())
        self.assertIn("Keep the warm key.", note.read_text())
        self.assertEqual(master.read_bytes(), b"working scene")
        self.assertFalse((self.root / "Renders").exists())

    def test_existing_tree_and_external_paths_stay_untouched(self):
        self.root.mkdir()
        (self.root / "source.c4d").write_bytes(b"existing")
        self.init(success=False)
        self.assertEqual(list(self.root.iterdir()), [self.root / "source.c4d"])
        self.root = self.base / "Fresh"
        self.init("--include", "../other", success=False)
        self.assertFalse((self.base / "other").exists())
        self.init()
        elsewhere = self.base / "External"
        elsewhere.mkdir()
        (self.root / "Assets").rmdir()
        (self.root / "Assets").symlink_to(elsewhere, target_is_directory=True)
        self.init("--include", "Assets/Models", success=False)
        self.assertFalse(list(elsewhere.iterdir()))

    def test_links_survive_moving_the_whole_project(self):
        self.init("--include", "Assets/Textures")
        master = self.root / "Scenes/blue-hour.hip"
        master.write_bytes(b"fixture")
        texture = self.root / "Assets/Textures/stone.png"
        texture.write_bytes(b"map")
        project = Project(master)
        link = project.relative(texture)
        self.assertEqual(link, "../Assets/Textures/stone.png")
        moved = self.base / "New location"
        shutil.move(self.root, moved)
        self.assertEqual((moved / "Scenes" / link).read_bytes(), b"map")
        outside = self.base / "other.png"
        outside.write_bytes(b"private")
        with self.assertRaises(ValueError):
            Project(moved / "Scenes/blue-hour.hip").relative(outside)
        with self.assertRaises(ValueError):
            Project(moved / "Scenes/blue-hour.hip").save()

    def test_new_reviews_use_project_root_and_legacy_reviews_keep_their_path(self):
        self.init()
        master = self.root / "Scenes/blue-hour.c4d"
        master.write_bytes(b"fixture")
        (self.root / "Previews/v002").mkdir()
        with Project(master).review() as batch:
            for variant in "AB":
                batch.path("SH010", variant, frame=48).write_bytes(b"still")
                batch.path("SH010", variant).write_bytes(b"clip")
        self.assertEqual(batch.folder, self.root / "Previews/v003")
        self.assertTrue((batch.folder / "Shots/SH010_v003_B.mp4").is_file())
        self.assertTrue((batch.folder / "Stills/SH010_v003_A_f0048.png").is_file())
        self.assertFalse((master.parent / "Previews").exists())

        legacy = self.base / "old/Scenes/working.blend"
        legacy.parent.mkdir(parents=True)
        legacy.write_bytes(b"legacy")
        with Project(legacy).review() as batch:
            batch.path("old").write_bytes(b"clip")
        self.assertEqual(batch.folder, legacy.parent / "Previews/v001")

    def test_find_native_models_by_path_without_opening_a_scene(self):
        import json
        self.init("--include", "Assets/Models")
        folder = self.root / "Assets/Models"
        for name in ("lamp.c4d", "lamp.ma", "lamp.blend", "lamp.usda", "lamp.hip", "lamp.txt"):
            (folder / name).touch()
        result = subprocess.check_output([sys.executable, "-B", str(SCRIPTS / "assets.py"),
                                          "find", "lamp", "--folder-only", str(folder)])
        self.assertEqual({Path(item["file"]).name for item in json.loads(result)},
                         {"lamp.c4d", "lamp.ma", "lamp.blend", "lamp.usda", "lamp.hip"})
