"""Offline: a fake MCP for Blender addon socket stands in for Blender."""
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/cgpilot/scripts"))

import blender_batch as bb


class FakeAddon:
    """Answers like the addon: one JSON command in, one JSON reply out, possibly in chunks."""

    def __init__(self):
        self.sock = socket.socket()
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen()
        self.port = self.sock.getsockname()[1]
        self.commands = []
        threading.Thread(target=self.serve, daemon=True).start()

    def serve(self):
        while True:
            try:
                client, _ = self.sock.accept()
            except OSError:
                return
            with client:
                data = b""
                while True:
                    data += client.recv(65536)
                    try:
                        command = json.loads(data)
                        break
                    except json.JSONDecodeError:
                        continue
                self.commands.append(command)
                code = command["params"].get("code", "")
                if command["type"] == "ping":
                    reply = {"status": "success", "result": {"pong": True}}
                elif "boom" in code:
                    reply = {"status": "error", "message": "NameError: boom"}
                else:
                    reply = {"status": "success", "result": {"executed": True, "result": "x" * 200000 + "\nok\n"}}
                raw = json.dumps(reply).encode()
                for i in range(0, len(raw), 4096):
                    client.sendall(raw[i:i + 4096])

    def close(self):
        self.sock.close()


class BlenderBatch(unittest.TestCase):
    def setUp(self):
        self.addon = FakeAddon()
        self.kw = {"port": self.addon.port}

    def tearDown(self):
        self.addon.close()

    def test_ping_and_chunked_reply(self):
        self.assertEqual(bb.send("ping", **self.kw), {"pong": True})
        out = bb.run_code("print('ok')", **self.kw)
        self.assertTrue(out.endswith("\nok\n"))
        sent = self.addon.commands[-1]
        self.assertEqual(sent["type"], "execute_code")
        self.assertIn(repr(str(bb.SCRIPTS)), sent["params"]["code"], "skill scripts must be importable in Blender")

    def test_errors_surface(self):
        with self.assertRaisesRegex(bb.BlenderError, "boom"):
            bb.run_code("boom", **self.kw)

    def test_snapshot_restores_settings(self):
        code = bb.snap_code("/tmp/x.png", engine="cycles", size=640, samples=8)
        compile(code, "snap", "exec")
        self.assertIn("finally:", code)
        for restored in ("saved[\"engine\"]", "saved[\"pct\"]", "saved[\"path\"]", "saved[\"cam\"]", "saved_samples"):
            self.assertIn(restored, code)
        # Blender 5 refuses PNG while the scene saves multilayer or video, and calls EEVEE by its old name.
        self.assertLess(code.index('img.media_type = "IMAGE"'), code.index('img.file_format = "PNG"'))
        self.assertIn("setattr(img, key, value)", code)
        self.assertIn('else "BLENDER_EEVEE"', code)

    def test_cli_run_then_snap(self):
        env = dict(os.environ, BLENDER_PORT=str(self.addon.port))
        proc = subprocess.run([sys.executable, "-B", str(ROOT / "skills/cgpilot/scripts/blender_batch.py"),
                               "run", "-c", "print(1)", "--snap", "/tmp/cg_snap.png"],
                              capture_output=True, text=True, env=env, timeout=30)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        types = [c["type"] for c in self.addon.commands]
        self.assertEqual(types, ["execute_code", "execute_code"])
        self.assertIn("bpy.ops.render.render", self.addon.commands[1]["params"]["code"])

    def test_cli_reports_failure(self):
        env = dict(os.environ, BLENDER_PORT=str(self.addon.port))
        proc = subprocess.run([sys.executable, "-B", str(ROOT / "skills/cgpilot/scripts/blender_batch.py"),
                               "run", "-c", "boom"], capture_output=True, text=True, env=env, timeout=30)
        self.assertEqual(proc.returncode, 1)
        self.assertIn("boom", proc.stderr)

    def test_launch_returns_when_listening(self):
        self.assertEqual(bb.launch(port=self.addon.port), "already listening")

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg missing")
    def test_compare(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for name, color, size in (("ref.png", "red", "320x180"), ("img.png", "blue", "640x360")):
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color={color}:s={size}",
                                "-frames:v", "1", str(tmp / name)], check=True)
            side, overlay = bb.compare(tmp / "ref.png", tmp / "img.png", tmp / "cmp.png", height=90)
            self.assertTrue(side.stat().st_size and overlay.stat().st_size)

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg missing")
    def test_sheet_bounds_size_and_keeps_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for name, color, size in (("a", "red", "1920x1080"), ("b", "lime", "1920x1080"), ("c", "blue", "600x900")):
                paths.append(Path(tmp) / f"{name}.png")
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color={color}:s={size}",
                                "-frames:v", "1", str(paths[-1])], check=True)
            out = bb.sheet(paths, Path(tmp) / "sheet.png")
            self.assertEqual(bb._image_size(out), (1280, 720))
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                 capture_output=True, check=True).stdout
            for x, y, channel in ((320, 180, 0), (960, 180, 1), (320, 540, 2)):
                pixel = raw[(y * 1280 + x) * 3:][:3]
                self.assertEqual(max(range(3), key=pixel.__getitem__), channel)
            with self.assertRaisesRegex(bb.BlenderError, "overwrite"):
                bb.sheet(paths, paths[0])


if __name__ == "__main__":
    unittest.main()
