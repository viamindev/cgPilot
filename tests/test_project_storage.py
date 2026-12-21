"""Exercise the public project CLI with a disposable home and real Git."""
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/cgpilot/scripts/project.py"


class Storage(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.cwd = self.home / "other"
        self.cwd.mkdir()
        self.root = self.home / "developer/First shot"
        self.script = self.home / "skill/scripts/project.py"
        self.script.parent.mkdir(parents=True)
        shutil.copyfile(SCRIPT, self.script)
        shutil.copytree(SCRIPT.parents[1] / "assets", self.script.parents[1] / "assets")
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(HOME=str(self.home), USERPROFILE=str(self.home), GIT_CONFIG_NOSYSTEM="1",
                        GIT_CONFIG_GLOBAL=os.devnull, PYTHONUTF8="1")

    def cli(self, *args, ok=True):
        result = subprocess.run([sys.executable, "-B", self.script, *args], cwd=self.cwd, env=self.env,
                                capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout.strip()

    def git(self, *args, cwd=None):
        return subprocess.check_output(["git", *args], cwd=cwd or self.root,
                                       env=self.env, encoding="utf-8").strip()

    def test_name_is_independent_of_cwd(self):
        self.git("init", "-q", cwd=self.cwd)
        self.assertEqual(Path(self.cli("init", "First shot")), self.root)
        self.cli("shot", "First shot", "SH010")
        self.assertTrue((self.root / "Scenes/SH010").is_dir())
        self.assertFalse((self.cwd / "First shot").exists())
        self.assertFalse((self.root / ".git").exists())

    def test_refuse_parent_repo_and_nested_projects_before_writing(self):
        repo = self.home / "repo"
        repo.mkdir()
        (repo / ".git").write_text("gitdir: ../elsewhere")
        self.cli("init", repo / "work", ok=False)
        self.assertFalse((repo / "work").exists())
        self.cli("init", self.cwd, ok=False)
        self.cli("init", self.script.parents[1] / "test-production", ok=False)
        self.cli("init", self.root)
        self.cli("init", self.root / "sub", ok=False)
        self.assertFalse((self.root / "sub").exists())
        self.git("init", "-q")
        self.cli("init", self.root)

    def test_redirected_developer_cannot_escape_into_repo(self):
        self.git("init", "-q", cwd=self.cwd)
        try:
            self.root.parent.symlink_to(self.cwd, target_is_directory=True)
        except OSError:
            self.skipTest("Directory symlinks unavailable")
        self.cli("init", "First shot", ok=False)
        self.assertFalse((self.cwd / "First shot").exists())

    def test_git_keeps_stage_decisions_and_excludes_production_data(self):
        self.root.mkdir(parents=True)
        ignore = self.root / ".gitignore"
        custom = b"# personal\r\nprivate.txt"
        ignore.write_bytes(custom)
        self.cli("init", self.root)
        rules = ignore.read_bytes()
        self.assertIn(custom, rules)
        self.git("init", "-q")
        self.cli("init", self.root)
        self.assertEqual(ignore.read_bytes(), rules)
        heavy = ["Stages/rig/r1/evidence/frame.png", "Stages/rig/r1/evidence/render.exr",
                 "Stages/rig/r1/evidence/cloth.bphys", "Previews/v001/clip.mp4",
                 "Renders/SH010/Beauty/0001.exr", "Exports/master.mov", "Cache/sim.bin",
                 "Scenes/main.blend", "Scenes/main.blend1", "Assets/Models/copy.glb",
                 "References/source.jpg", "Assets/Audio/temp.wav", "Comp/SH010/Output/out.bin",
                 ".venv/bin/python", "Build/local.bin", "private.txt",
                 "work/frames/f103.rgba", "work/bd/Combined.raw", "work/scratch.yuv",
                 "work/color40/dry.pkl", "work/dump.npy", "work/QHD/tmp.npz",
                 "Assets/Models/botany/model.bin", "Assets/Models/base.bin"]
        keep = ["Scripts/build.py", "settings.toml", "work/frames/build.py",
                "work/QHD/manifest.json", "Assets/Models/botany/manifest.json", "Scripts/sample.bin", "Stages/state.json",
                "Stages/rig/r1/evidence/manifest.json", "Stages/rig/r1/reviews/reviewer.md",
                "Stages/rig/r1/gatekeeper.md", "Assets/credits.md"]
        for name in heavy + keep:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"fixture")
        for name in heavy:
            self.assertIn(".gitignore:", self.git("check-ignore", "-v", "--", name))
        expected = set(keep + ["PROJECT.md", ".gitignore"])
        status = self.git("status", "--porcelain", "-uall")
        self.assertEqual({line[3:] for line in status.splitlines()}, expected)
        self.git("add", ".")
        self.assertEqual(set(self.git("ls-files").splitlines()), expected)
        self.assertTrue(all((self.root / name).exists() for name in heavy))

    def test_audit_reports_tracked_outputs_without_changing_index_or_work(self):
        self.cli("init", self.root)
        self.git("init", "-q")
        path = self.root / "Stages/rig/r1/evidence/frame.exr"
        path.parent.mkdir(parents=True)
        path.write_bytes(b"keep")
        self.git("add", "-f", "Stages")
        before = self.git("ls-files", "-s")
        report = self.cli("audit", self.root)
        self.assertIn("Stages/rig/r1/evidence/frame.exr", report)
        self.assertIn("size-pack:", report)
        self.assertEqual(self.git("ls-files", "-s"), before)
        self.assertEqual(path.read_bytes(), b"keep")

    def test_default_does_not_resume_a_different_project_with_same_name(self):
        local = self.cwd / "First shot"
        self.cli("init", local)
        self.cli("shot", "First shot", "SH010")
        self.assertTrue((self.root / "Scenes/SH010").is_dir())
        self.assertFalse((local / "Scenes/SH010").exists())
        self.cli("shot", "./First shot", "SH020")
        self.assertTrue((local / "Scenes/SH020").is_dir())

    def test_existing_rules_gain_raw_exclusions_once_and_keep_overrides(self):
        self.cli("init", self.root)
        ignore = self.root / ".gitignore"
        previous = b"# cgPilot local production files v1\r\n/Cache/\r\n!work/keep.npy"
        ignore.write_bytes(previous)
        self.git("init", "-q")
        self.cli("init", self.root)
        updated = ignore.read_bytes()
        self.assertTrue(updated.endswith(previous))
        self.assertEqual(updated.count(b"/Cache/"), 1)
        self.assertIn("*.npy", self.git("check-ignore", "-v", "--no-index", "work/temp.npy"))
        (self.root / "work").mkdir()
        (self.root / "work/keep.npy").touch()
        self.assertIn("work/keep.npy", self.git("status", "--porcelain", "-uall"))
        self.cli("init", self.root)
        self.assertEqual(ignore.read_bytes(), updated)
