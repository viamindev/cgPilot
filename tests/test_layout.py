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
        self.root = self.base / "Test Project"

    def init(self, *args, success=True):
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "project.py"), "init", str(self.root), *args],
            text=True, capture_output=True, cwd=self.base)
        self.assertEqual(proc.returncode == 0, success, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)

    def shot(self, *args, success=True):
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "project.py"), "shot", str(self.root), *args],
            text=True, capture_output=True, cwd=self.base)
        self.assertEqual(proc.returncode == 0, success, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)

    def test_shot_keeps_approved_master_and_existing_records_in_place(self):
        self.init()
        legacy = self.root / "Scenes/Final.blend"
        legacy.write_bytes(b"approved")
        note = self.root / "PROJECT.md"
        note.write_text(note.read_text() + "\nSH020 uses Scenes/Final.blend\n")
        self.shot("SH010")
        new = self.root / "Scenes/SH010/Approach.blend"
        new.write_bytes(b"work")
        self.shot("SH010")
        self.assertEqual(new.read_bytes(), b"work")
        self.assertEqual(legacy.read_bytes(), b"approved")
        self.assertIn("SH020 uses Scenes/Final.blend", note.read_text())
        self.assertEqual(sorted(p.name for p in self.root.iterdir()),
                         [".gitignore", "Assets", "PROJECT.md", "Previews", "Scenes"])

    def test_shot_creates_role_first_paths_without_inventing_versions(self):
        self.shot("SH010", "SH020", "--include", "References", "Renders", "Comp")
        for shot in ("SH010", "SH020"):
            for section in ("Scenes", "Previews", "References"):
                self.assertEqual(list((self.root / section / shot).iterdir()), [])
            for section, parts in (("Renders", ["Beauty", "Passes"]),
                                   ("Comp", ["Media", "Output", "Precomps", "Projects"])):
                folder = self.root / section / shot
                self.assertEqual(sorted(p.name for p in folder.iterdir()), parts)
                for part in parts:
                    self.assertEqual(list((folder / part).iterdir()), [])
        self.assertFalse((self.root / "Shots").exists())
        self.assertFalse((self.root / "Assets/SH010").exists())
        art = self.root / "Previews/SH020/v002/Stills/test.png"
        art.parent.mkdir(parents=True)
        art.write_bytes(b"approved")
        self.shot("SH020")
        self.assertEqual(art.read_bytes(), b"approved")

    def test_shots_share_assets_but_isolate_work_and_requested_sections(self):
        self.shot("SH010", "SH020", "--include", "Cache", "Renders", "Comp", "Scripts")
        shared = self.root / "Assets/Studio.exr"
        shared.write_bytes(b"shared image")
        for shot in ("SH010", "SH020"):
            master = self.root / "Scenes" / shot / "Master.c4d"
            master.write_bytes(shot.encode())
            for section in ("Cache", "Renders", "Comp", "Scripts"):
                self.assertTrue((self.root / section / shot).is_dir())
            (self.root / "Cache" / shot / "smoke.vdb").write_bytes(shot.encode())
            link = Project(master, root=self.root).relative("Assets/Studio.exr")
            self.assertEqual(link, "../../Assets/Studio.exr")
            self.assertTrue((master.parent / link).samefile(shared))
        self.assertEqual((self.root / "Cache/SH010/smoke.vdb").read_bytes(), b"SH010")
        self.assertEqual(list((self.root / "Assets").iterdir()), [shared])
        self.assertFalse((self.root / "Exports").exists())

    def test_shot_reviews_use_one_project_batch_after_relocation(self):
        self.shot("SH010", "SH020")
        for shot in ("SH010", "SH020"):
            (self.root / "Scenes" / shot / "Car.blend").write_bytes(b"asset")
        moved = self.root.rename(self.base / "On another device")
        first, second = [Project(moved / "Scenes" / shot / "Car.blend")
                         for shot in ("SH010", "SH020")]
        with first.review() as batch:
            for shot in ("SH010", "SH020"):
                batch.path(shot, "A").write_bytes(b"movie")
        self.assertEqual(batch.folder, moved / "Previews/SH010/v001")
        self.assertEqual(sorted(p.name for p in batch.files),
                         ["SH010_v001_A.mp4", "SH020_v001_A.mp4"])
        with second.review() as followup:
            followup.path("SH020", frame=6).write_bytes(b"image")
        self.assertEqual(followup.folder, moved / "Previews/SH020/v002")
        self.assertTrue((followup.folder / "Stills/SH020_v002_f0006.png").is_file())
        for shot in ("SH010", "SH020"):
            self.assertEqual((moved / "Previews" / shot / "v001/Shots" /
                              f"{shot}_v001_A.mp4").read_bytes(), b"movie")
        self.assertFalse((moved / "Previews/v001").exists())
        self.assertFalse(any((moved / "Scenes").rglob("Previews")))

    def test_shot_rejects_bad_ids_and_linked_sections_before_creating_the_batch(self):
        for bad in ("..", "../outside", "one/two", r"..\other", "SH010.", "COM1", "v003", "Edit"):
            self.shot("SH010", bad, success=False)
            self.assertFalse(self.root.exists())
        self.init("--include", "Cache")
        external = self.base / "External"
        external.mkdir()
        (self.root / "Cache/SH020").symlink_to(external, target_is_directory=True)
        self.shot("SH010", "SH020", "--include", "Renders", "Cache", success=False)
        self.assertFalse(any((self.root / "Scenes").iterdir()))
        self.assertFalse((self.root / "Renders").exists())
        self.assertFalse(any(external.iterdir()))

    def test_separate_shots_cannot_publish_unrelated_batches_with_one_number(self):
        self.shot("SH010", "SH020")
        previews = self.root / "Previews"
        (previews / "v004").mkdir()
        (previews / "SH020/v007").mkdir()
        first, second = [self.root / "Scenes" / shot / "master.ma" for shot in ("SH010", "SH020")]
        for master in (first, second):
            master.write_bytes(b"fixture")
        with self.assertRaises(FileExistsError):
            with Project(first).review() as older:
                older.path("SH010").write_bytes(b"old")
                with Project(second).review() as newer:
                    newer.path("SH020").write_bytes(b"new")
        self.assertEqual((previews / "SH020/v008/Shots/SH020_v008.mp4").read_bytes(), b"new")
        self.assertFalse((previews / "SH010/v008").exists())
        with Project(first).review() as retry:
            retry.path("SH010", "A", frame=1).write_bytes(b"image A")
            retry.path("SH010", "B", frame=1).write_bytes(b"image B")
        self.assertEqual(retry.folder, previews / "SH010/v009")
        self.assertTrue(all(path.is_file() for path in retry.files))

    def test_shared_master_can_review_a_cut_or_individual_shots(self):
        self.shot("SH010", "Opening")
        master = self.root / "Scenes/Cut.blend"
        master.write_bytes(b"fixture")
        project = Project(master)
        with project.review(scope="shared") as cut:
            cut.path("FullCut").write_bytes(b"fixture")
        with project.review(scope="shots") as shots:
            for shot in ("SH010", "Opening"):
                shots.path(shot).write_bytes(b"fixture")
        previews = self.root / "Previews"
        self.assertEqual(cut.files, [previews / "v001/Shots/FullCut_v001.mp4"])
        self.assertEqual(shots.files, [previews / name / f"v002/Shots/{name}_v002.mp4"
                                       for name in ("Opening", "SH010")])
        self.assertTrue(all(path.is_file() for path in cut.files + shots.files))

    def test_partial_or_misdirected_batch_never_publishes_any_shot(self):
        self.shot("SH010", "SH020")
        master = self.root / "Scenes/SH010/Shot.hip"
        master.write_bytes(b"fixture")
        project = Project(master)
        with self.assertRaises(ValueError), project.review() as batch:
            batch.path("SH010").write_bytes(b"movie")
            batch.path("SH020")
        for unknown in ("SH030", "SHO30", "Opening"):
            with self.subTest(shot=unknown), self.assertRaises(ValueError), project.review() as batch:
                batch.path("SH010").write_bytes(b"movie")
                batch.path(unknown).write_bytes(b"wrong shot")
        previews = self.root / "Previews"
        self.assertEqual(list(previews.glob("*/v*")), [])
        self.assertEqual(list(previews.glob(".*")), [])

    def test_missing_shot_folder_cannot_redirect_a_review(self):
        self.shot("SH010", "SH020")
        master = self.root / "Scenes/SH010/Shot.hip"
        master.write_bytes(b"fixture")
        (self.root / "Previews/SH010").rmdir()
        with self.assertRaises(ValueError), Project(master).review() as batch:
            batch.path("SH020").write_bytes(b"fixture")
        self.assertFalse(any((self.root / "Previews").rglob("v*")))

    def test_existing_flat_reviews_and_new_shots_keep_one_numbering_sequence(self):
        self.init()
        old = self.root / "Scenes/Legacy.ma"
        old.write_bytes(b"old")
        previews = self.root / "Previews"
        (previews / "v009").mkdir()
        self.shot("SH030")
        new = self.root / "Scenes/SH030/New.ma"
        new.write_bytes(b"new")
        with self.assertRaises(FileExistsError):
            with Project(old).review() as delayed:
                delayed.path("Older").write_bytes(b"legacy")
                with Project(new).review() as current:
                    current.path("SH030").write_bytes(b"new")
        self.assertEqual(current.folder, previews / "SH030/v010")
        with Project(old).review() as retry:
            retry.path("Older").write_bytes(b"legacy")
        self.assertEqual(retry.folder, previews / "v011")
        self.assertFalse((previews / "v010").exists())

    def test_minimal_project_and_repeatable_expansion(self):
        self.init()
        self.assertEqual(sorted(p.name for p in self.root.iterdir()),
                         [".gitignore", "Assets", "PROJECT.md", "Previews", "Scenes"])
        note = self.root / "PROJECT.md"
        self.assertIn("Scenes/", note.read_text())
        note.write_text(note.read_text() + "\nKeep the warm key.\n")
        master = self.root / "Scenes/test-project.ma"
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
        master = self.root / "Scenes/test-project.hip"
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
            Project(moved / "Scenes/test-project.hip").relative(outside)
        with self.assertRaises(ValueError):
            Project(moved / "Scenes/test-project.hip").save()

    def test_new_reviews_use_project_root_and_legacy_reviews_keep_their_path(self):
        self.init()
        master = self.root / "Scenes/test-project.c4d"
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
