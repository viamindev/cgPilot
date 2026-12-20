"""Portable installation and Windows path checks, with isolated user profiles."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/cgpilot/scripts"))
import blender_batch
from project import Project, prepare


class Windows(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve() / "Тест пользователя"
        self.home.mkdir()

    def install(self, client, repo=ROOT):
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        for key in ("CODEX_HOME", "CLAUDE_CONFIG_DIR"):
            env.pop(key, None)
        return subprocess.run([sys.executable, "-B", str(repo if repo.is_file() else repo / "install.py"), client],
                              env=env, capture_output=True, timeout=30)

    def test_install_skill_and_four_roles(self):
        for client, folder, ext in [("codex", ".agents", "toml"), ("claude", ".claude", "md")]:
            result = self.install(client)
            self.assertEqual(result.returncode, 0, result.stderr)
            skill = self.home / folder / "skills/cgpilot/SKILL.md"
            self.assertEqual(skill.read_text(encoding="utf-8"),
                             (ROOT / "skills/cgpilot/SKILL.md").read_text(encoding="utf-8"))
            roles = self.home / ("." + client) / "agents"
            self.assertEqual(len(list(roles.glob(f"cgpilot*.{ext}"))), 4)

    def test_update_preserves_local_changes_before_writing_any_files(self):
        repo = self.home / "Исходный код"
        for folder in ("skills/cgpilot", "agents"):
            shutil.copytree(ROOT / folder, repo / folder)
        shutil.copyfile(ROOT / "install.py", repo / "install.py")
        self.assertEqual(self.install("codex", repo).returncode, 0)
        self.assertEqual(self.install("codex", repo).returncode, 0)
        local = self.home / ".codex/agents/cgpilot_scout.toml"
        skill = self.home / ".agents/skills/cgpilot/SKILL.md"
        original, profile = skill.read_bytes(), local.read_bytes()
        (repo / "skills/cgpilot/SKILL.md").write_bytes(b"new")
        local.write_bytes(b"custom")
        self.assertNotEqual(self.install("codex", repo).returncode, 0)
        self.assertEqual((skill.read_bytes(), local.read_bytes()), (original, b"custom"))
        local.write_bytes(profile)
        self.assertEqual(self.install("codex", repo).returncode, 0)
        self.assertEqual(skill.read_bytes(), b"new")

    def test_existing_role_blocks_fresh_install(self):
        role = self.home / ".codex/agents/cgpilot/cgpilot_reviewer.toml"
        role.parent.mkdir(parents=True)
        role.write_bytes(b"custom")
        self.assertNotEqual(self.install("codex").returncode, 0)
        self.assertEqual(role.read_bytes(), b"custom")
        self.assertFalse((self.home / ".agents/skills/cgpilot").exists())

    def test_blender_discovery_and_override(self):
        for version in ("4.9", "4.10"):
            exe = self.home / "Blender Foundation" / ("Blender " + version) / "blender.exe"
            exe.parent.mkdir(parents=True)
            exe.touch()
        with patch.object(blender_batch.platform, "system", return_value="Windows"), patch.dict(
                os.environ, {"ProgramFiles": str(self.home), "PATH": "", "BLENDER_BIN": ""}):
            self.assertEqual(blender_batch.blender_bin(), str(exe))
            os.environ["BLENDER_BIN"] = str(self.home / "Custom Blender/blender.exe")
            self.assertEqual(blender_batch.blender_bin(), os.environ["BLENDER_BIN"])

    def test_project_with_unicode_and_spaces(self):
        root = prepare(self.home / "Сцена 01", shots=["SH010"])
        master = root / "Scenes/SH010/План 1.blend"
        master.write_bytes(b"scene")
        asset = root / "Assets/Ткань 02.png"
        asset.write_bytes(b"texture")
        project = Project(master)
        self.assertEqual(project.relative(asset), "../../Assets/Ткань 02.png")
        with project.review() as batch:
            batch.path("SH010", frame=1).write_bytes(b"still")
        self.assertEqual(batch.files[0].read_bytes(), b"still")

    def test_release_installs_both_clients_and_protects_edits(self):
        package = self.home / "Пакет установки.pyz"
        subprocess.run([sys.executable, ROOT / "plugins/windows.py", package], check=True)
        for client, folder, ext in (("codex", ".agents", "toml"), ("claude", ".claude", "md")):
            for _ in range(2):
                result = self.install(client, package)
                self.assertEqual(result.returncode, 0, result.stderr)
            skill = self.home / folder / "skills/cgpilot/SKILL.md"
            self.assertEqual(skill.read_text(encoding="utf-8"),
                             (ROOT / "skills/cgpilot/SKILL.md").read_text(encoding="utf-8"))
            roles = self.home / ("." + client) / "agents"
            self.assertEqual(len(list(roles.glob(f"cgpilot*.{ext}"))), 4)
            skill.write_bytes(b"edited")
            self.assertNotEqual(self.install(client, package).returncode, 0)
            self.assertEqual(skill.read_bytes(), b"edited")

    def test_powershell_quick_start_verifies_download_before_install(self):
        import re
        import shlex
        package = self.home / "cgpilot.pyz"
        subprocess.run([sys.executable, ROOT / "plugins/windows.py", package], check=True)
        data = package.read_bytes()
        docs = (ROOT / "docs/install.md").read_text(encoding="utf-8")
        for client, folder in (("codex", ".agents"), ("claude", ".claude")):
            command, = re.findall(r'^python -I -c ".+" ' + client + r'$', docs, re.M)
            for readme in ("README.md", "README.ru.md"):
                self.assertIn(command, (ROOT / readme).read_text(encoding="utf-8"))
            url, = re.findall(r"https://github.com/viamindev/cgPilot/releases/download/v[\d.]+/cgpilot.pyz", command)
            local = command.replace(url, package.as_uri())
            args = (["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", local + "; exit $LASTEXITCODE"]
                    if os.name == "nt" else [sys.executable, *shlex.split(local)[1:]])
            env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
            for key in ("CODEX_HOME", "CLAUDE_CONFIG_DIR"):
                env.pop(key, None)
            skill = self.home / folder / "skills/cgpilot/SKILL.md"
            package.write_bytes(data + b"bad")
            bad = subprocess.run(args, env=env, capture_output=True, timeout=30)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn(b"SHA-256", bad.stderr)
            self.assertFalse(skill.exists())
            package.write_bytes(data)
            good = subprocess.run(args, env=env, capture_output=True, timeout=30)
            self.assertEqual(good.returncode, 0, good.stderr)
            self.assertTrue(skill.exists())
