"""Exercise the journal command with isolated device folders and an in-memory GitHub API."""
import base64
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/cgpilot/scripts"))
import journal


class GitHub:
    repo = "artist/notes"

    def __init__(self):
        self.private = True
        self.id = 73
        self.content = None
        self.sha = None
        self.updates = 0

    def __call__(self, path, body=None):
        if path == "repos/" + self.repo:
            return dict(id=self.id, full_name=self.repo, private=self.private,
                        visibility="private" if self.private else "public",
                        permissions={"admin": True}, fork=False)
        if path != f"repos/{self.repo}/contents/Experience.md":
            raise AssertionError("Unexpected destination")
        if body is not None:
            if self.sha != body.get("sha"):
                raise ValueError("Stale SHA")
            self.content = base64.b64decode(body["content"], validate=True)
            self.sha = hashlib.sha1(self.content).hexdigest()
            self.updates += 1
            return {"content": {"sha": self.sha}}
        if self.content is None:
            return None
        return dict(type="file", encoding="base64", sha=self.sha,
                    content=base64.b64encode(self.content).decode())


class Journal(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.one = Path(folder.name) / "first"
        self.two = Path(folder.name) / "second"
        self.one.mkdir()
        self.remote = GitHub()
        self.file = self.one / "Experience.md"
        self.other = self.two / "Experience.md"
        self.file.write_text("Test specular highlights at the closest distance.\n")

    def run_on(self, device, *args):
        return journal.run(device, list(args), self.remote)

    def link_devices(self):
        self.run_on(self.one, "connect", self.remote.repo)
        self.assertIsNone(self.remote.content)
        self.run_on(self.one, "push")
        self.run_on(self.two, "connect", self.remote.repo)
        self.run_on(self.two, "pull")

    def test_round_trip_between_devices(self):
        self.link_devices()
        self.assertEqual(self.other.read_bytes(), self.file.read_bytes())
        self.other.write_text("Check at viewing size first.\n")
        self.run_on(self.two, "push")
        self.run_on(self.one, "pull")
        self.assertEqual(self.file.read_text(), "Check at viewing size first.\n")
        self.run_on(self.one, "push")
        self.assertEqual(self.remote.updates, 2)

    def test_conflict_preserves_both_versions(self):
        self.link_devices()
        self.file.write_text("New decision on the first device.")
        self.other.write_text("Different decision on the second device.")
        self.run_on(self.one, "push")
        for action in ("pull", "push"):
            with self.assertRaisesRegex(ValueError, "Conflict"):
                self.run_on(self.two, action)
        self.assertEqual(self.other.read_text(), "Different decision on the second device.")
        self.assertEqual(self.remote.content, b"New decision on the first device.")
        self.other.write_bytes(self.remote.content)
        self.run_on(self.two, "pull")
        self.other.write_text("Both decisions reconciled.")
        self.run_on(self.two, "push")
        self.assertEqual(self.remote.content, b"Both decisions reconciled.")

    def test_refuse_public_repo_even_after_setup(self):
        self.remote.private = False
        with self.assertRaisesRegex(ValueError, "private"):
            self.run_on(self.one, "connect", self.remote.repo)
        self.remote.private = True
        self.run_on(self.one, "connect", self.remote.repo)
        self.remote.private = False
        for action in ("pull", "push"):
            with self.assertRaisesRegex(ValueError, "private"):
                self.run_on(self.one, action)
        self.assertIsNone(self.remote.content)

    def test_refuse_recreated_destination_and_invalid_urls(self):
        for url in ("https://example.org/a/b", "artist/notes/../other", "artist/notes?x"):
            with self.assertRaises(ValueError):
                self.run_on(self.one, "connect", url)
        self.run_on(self.one, "connect", self.remote.repo)
        self.remote.id = 74
        with self.assertRaises(ValueError):
            self.run_on(self.one, "push")
        self.assertEqual(self.remote.updates, 0)

    def test_only_the_real_journal_can_leave_the_device(self):
        projects = self.one / "Projects"
        projects.mkdir()
        record = projects / "local.md"
        record.write_text("Sensitive project history")
        self.run_on(self.one, "connect", self.remote.repo)
        for args in (["push", str(record)], ["push", "Experience.md"], ["upload"]):
            with self.assertRaises(ValueError):
                self.run_on(self.one, *args)
        self.file.unlink()
        self.file.symlink_to(record)
        with self.assertRaises(ValueError):
            self.run_on(self.one, "push")
        self.assertIsNone(self.remote.content)
        self.file.unlink()
        self.file.write_text("One lesson")
        self.run_on(self.one, "push")
        self.assertEqual(self.remote.content, b"One lesson")
        self.assertEqual(record.read_text(), "Sensitive project history")

    def test_disconnect_and_fresh_install_are_local_only(self):
        def offline(*args):
            raise AssertionError("Unexpected network access")
        for action in ("pull", "push"):
            self.assertIn("Local only", journal.run(self.one, [action], offline))
        self.run_on(self.one, "connect", self.remote.repo)
        with self.assertRaises(ValueError):
            self.run_on(self.one, "connect", self.remote.repo)
        journal.run(self.one, ["disconnect"], offline)
        self.assertIn("Local only", journal.run(self.one, ["push"], offline))
        self.assertTrue(self.file.is_file())

    def test_edit_during_download_is_kept(self):
        self.run_on(self.one, "connect", self.remote.repo)
        self.run_on(self.one, "push")
        self.run_on(self.two, "connect", self.remote.repo)

        def concurrent_edit(path, body=None):
            if path.endswith("/Experience.md"):
                self.other.write_text("Edited while waiting")
            return self.remote(path, body)

        with self.assertRaisesRegex(ValueError, "changed"):
            journal.run(self.two, ["pull"], concurrent_edit)
        self.assertEqual(self.other.read_text(), "Edited while waiting")

    def test_refuse_empty_binary_or_linked_remote_and_keep_last_copy(self):
        self.run_on(self.one, "connect", self.remote.repo)
        for data in (b"", b"binary\x00data", b"\xff", b"x" * 300000):
            self.file.write_bytes(data)
            with self.assertRaises(ValueError):
                self.run_on(self.one, "push")
        self.assertIsNone(self.remote.content)
        self.file.write_text("Known good")
        self.run_on(self.one, "push")
        self.run_on(self.two, "connect", self.remote.repo)

        def linked(path, body=None):
            data = self.remote(path, body)
            if path.endswith("/Experience.md"):
                data["type"] = "symlink"
            return data

        with self.assertRaises(ValueError):
            journal.run(self.two, ["pull"], linked)
        self.assertFalse(self.other.exists())

    def test_command_is_local_until_connected(self):
        import os
        import subprocess
        env = dict(os.environ, HOME=str(self.one), PATH="")
        cli = [sys.executable, "-B", journal.__file__]
        result = subprocess.run(cli + ["pull"], env=env, capture_output=True)
        self.assertIn(b"Local only", result.stdout)
        self.assertEqual(result.returncode, 0)
        invalid = subprocess.run(cli + ["push", "wrong.md"], env=env, capture_output=True)
        self.assertNotEqual(invalid.returncode, 0)
        self.assertNotIn(b"Traceback", invalid.stderr)

    def test_journal_must_stay_outside_git_checkouts(self):
        (self.one / ".git").mkdir()
        with self.assertRaisesRegex(ValueError, "checkout"):
            self.run_on(self.one, "connect", self.remote.repo)
        self.assertIsNone(self.remote.content)
