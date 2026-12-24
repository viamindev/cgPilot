"""Run offline with temporary fixtures. No Blender session or asset library required."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "cgpilot"
sys.path.insert(0, str(SKILL / "scripts"))

import assets
from preview import preview, verify_preview
from project import Project


class Distribution(unittest.TestCase):
    def test_shared_checkout_supports_linked_codex_skills(self):
        # Codex CLI 0.177.4 skips user skills linked from a Claude plugin root.
        # Claude Code can discover the same checkout without a manifest.
        self.assertFalse((ROOT / ".claude-plugin/plugin.json").exists())

    def test_codex_plugin_carries_the_current_skill(self):
        # Codex renames linked skills under a plugin root, so the manifest stays out of the repo root.
        self.assertFalse((ROOT / ".codex-plugin").exists())
        market = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        entry = market["plugins"][0]
        plugin = ROOT / entry["source"]["path"]
        manifest = json.loads((plugin / ".codex-plugin/plugin.json").read_text())
        version = yaml.safe_load((SKILL / "SKILL.md").read_text().split("---", 2)[1])["metadata"]["version"]
        self.assertEqual((entry["name"], manifest["name"], manifest["version"]), ("cgpilot", "cgpilot", version))
        self.assertTrue(manifest["description"] and manifest["author"]["name"] and manifest["interface"]["displayName"])
        # Codex copies plugins without following links, so the plugin holds a real copy.
        copy = plugin / manifest["skills"] / SKILL.name
        files = lambda root: {f.relative_to(root): f.read_bytes() for f in root.rglob("*")
                              if f.is_file() and "__pycache__" not in f.parts and f.name != ".DS_Store"}
        self.assertFalse(copy.is_symlink())
        self.assertEqual(files(copy), files(SKILL), "Run: python3 plugins/sync.py")
        claude = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())["plugins"]
        self.assertEqual([(p["source"], p["version"], p["strict"]) for p in claude], [("./", version, False)])
        pins = set(re.findall(r"\bv(\d+\.\d+\.\d+)\b", (ROOT / "docs/install.md").read_text()))
        self.assertEqual(pins, {version}, "Pin docs/install.md to the current release")

    def test_codex_metadata(self):
        front, header, body = (SKILL / "SKILL.md").read_text().split("---", 2)
        self.assertEqual(front, "")
        meta = yaml.safe_load(header)
        self.assertEqual(meta["name"], SKILL.name)
        self.assertTrue(0 < len(meta["description"]) <= 1024)
        self.assertTrue(body.strip())
        self.assertEqual(meta["license"], "MIT")
        self.assertRegex(meta["metadata"]["version"], r"^\d+\.\d+\.\d+$")
        self.assertEqual((SKILL / "LICENSE.txt").read_bytes(), (ROOT / "LICENSE").read_bytes())
        ui = yaml.safe_load((SKILL / "agents/openai.yaml").read_text())["interface"]
        self.assertIn("$" + meta["name"], ui["default_prompt"])
        agent = ROOT / "agents" / "cgpilot_scout.toml"
        scout = tomllib.loads(agent.read_text())
        self.assertEqual(scout["name"], agent.stem)
        self.assertTrue(scout["developer_instructions"] and scout["description"])

    def test_claude_scout_can_review_without_scene_or_shell_tools(self):
        agent = ROOT / "agents/cgpilot-scout.md"
        header = agent.read_text().split("---", 2)[1]
        meta = yaml.safe_load(header)
        tools = {item.strip() for item in meta["tools"].split(",")}
        self.assertEqual(meta["name"], agent.stem)
        self.assertTrue(meta["description"])
        self.assertIn("Read", tools)
        self.assertLessEqual(tools, {"Read", "Glob", "Grep", "WebSearch", "WebFetch"})

    def test_motion_reviewer_profiles_match(self):
        agents = ROOT / "agents"
        codex = tomllib.loads((agents / "cgpilot_motion_reviewer.toml").read_text())
        _, header, brief = (agents / "cgpilot-motion-reviewer.md").read_text().split("---", 2)
        claude = yaml.safe_load(header)
        self.assertEqual((codex["name"], codex["model"], codex["model_reasoning_effort"]),
                         ("cgpilot_motion_reviewer", "gpt-6.3-astra", "medium"))
        self.assertEqual((claude["name"], claude["model"], claude["effort"], claude["tools"]),
                         ("cgpilot-motion-reviewer", "claude-opus-5-6", "medium", "Read, WebSearch, WebFetch"))
        self.assertEqual(codex["description"], claude["description"])
        self.assertTrue(brief.strip())
        self.assertEqual(codex["developer_instructions"].strip(), brief.strip())

    def test_links_survive_standalone_install(self):
        for doc in ROOT.rglob("*.md"):
            base = SKILL if doc.is_relative_to(SKILL) else ROOT
            for link in re.findall(r"\]\(([^ )#]+)", doc.read_text()):
                if link.startswith("https://"):
                    continue
                with self.subTest(doc=doc.name, link=link):
                    target = (doc.parent / link).resolve(strict=True)
                    self.assertTrue(target.is_relative_to(base))

    def test_distribution_contains_only_source_files(self):
        for folder in (SKILL, ROOT / "agents"):
            for path in folder.rglob("*"):
                if "__pycache__" in path.parts or path.name == ".DS_Store":
                    continue
                self.assertFalse(path.is_symlink(), path)
                if path.is_file():
                    self.assertIn(path.suffix, {".md", ".py", ".yaml", ".toml", ".txt"})
                    self.assertNotIn(path.name, {"Experience.md", "Decisions.md"})
                    self.assertNotRegex(path.read_text(), r"/(?:Users|home)/[^/\s]+/")


class Scratch(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.enterContext(patch.object(assets, "CACHE", self.base / "cache"))
        self.enterContext(patch.object(assets, "POOL", self.base / "pool"))
        self.network = self.enterContext(patch.object(assets, "request", side_effect=AssertionError))


class Assets(Scratch):
    def cache_listing(self, filename, key):
        catalog = assets.CACHE / "maps" / filename
        catalog.parent.mkdir(parents=True, exist_ok=True)
        catalog.write_text(json.dumps({key: {"name": key.title()}}))

    def test_bad_bundle_metadata_does_not_hide_nested_models(self):
        model = assets.POOL / "trees" / "mesh" / "fir.blend"
        model.parent.mkdir(parents=True)
        model.touch()
        manifest = model.parent.parent / "source.json"
        args = SimpleNamespace(query="fir", kind="model", folder=None, folder_only=None,
                               online=False, limit=1)
        for key, kind in [("bad id", "model"), ("fir", "unknown")]:
            with self.subTest(key=key, kind=kind):
                manifest.write_text(json.dumps({
                    "provider": "Poly Haven", "source": "https://polyhaven.com/a/fir",
                    "id": key, "kind": kind}))
                self.assertEqual([x.get("file") for x in assets.find(args)], [str(model)])

    def test_hdri_search_ignores_diffuse_images_in_library_and_cache(self):
        assets.POOL.mkdir()
        (assets.POOL / "sky_diffuse.jpg").touch()
        self.cache_listing("hdris.json", "sky")
        (assets.CACHE / "maps" / "sky_diffuse.jpg").touch()
        args = SimpleNamespace(query="sky", kind="hdri", folder=None, folder_only=None,
                               online=False, limit=1)
        result = assets.find(args)[0]
        self.assertEqual(result["id"], "sky")
        self.assertNotIn("file", result)
        for suffix in (".hdr", ".EXR"):
            with self.subTest(suffix=suffix):
                environment = assets.POOL / ("sky" + suffix)
                environment.touch()
                self.assertEqual(assets.find(args)[0].get("file"), str(environment))
                environment.unlink()

    def test_shared_library_model_precedes_exact_catalog_hit(self):
        fir = assets.POOL / "woodland" / "canopy" / "mature_fir.blend"
        fir.parent.mkdir(parents=True)
        fir.touch()
        self.cache_listing("models.json", "fir")
        args = SimpleNamespace(query="fir", kind="model", folder=None, folder_only=None,
                               online=False, limit=1)
        self.assertEqual(assets.find(args)[0].get("file"), str(fir))
        self.network.assert_not_called()

    def test_project_and_shared_variants_remain_available_without_catalog_duplicates(self):
        project = self.base / "scene-assets"
        bundles = [project / "fir-2k", assets.POOL / "trees" / "fir-1k"]
        for folder in bundles:
            folder.mkdir(parents=True)
            (folder / "source.json").write_text(json.dumps({
                "provider": "Poly Haven", "source": "https://polyhaven.com/a/fir",
                "id": "fir", "kind": "model"}))
            (folder / "fir.gltf").touch()
        self.cache_listing("models.json", "fir")
        args = SimpleNamespace(query="fir", kind="model", folder=project, folder_only=None,
                               online=False, limit=5)
        self.assertEqual([x.get("file") for x in assets.find(args)], list(map(str, bundles)))
        self.network.assert_not_called()

    def test_restricted_folder_skips_shared_library_and_external_links(self):
        elsewhere = assets.POOL / "fir.blend"
        elsewhere.parent.mkdir()
        elsewhere.touch()
        folder = self.base / "approved"
        folder.mkdir()
        (folder / "fir.blend").symlink_to(elsewhere)
        (folder / "linked").symlink_to(assets.POOL, target_is_directory=True)
        (folder / ".partial-fir").mkdir()
        (folder / ".partial-fir" / "fir.blend").touch()
        args = SimpleNamespace(query="fir", kind="model", folder=None, folder_only=folder,
                               online=False, limit=5)
        self.cache_listing("models.json", "fir")
        self.assertEqual(assets.find(args), [])
        self.network.assert_not_called()

    def test_empty_install_and_local_search(self):
        args = SimpleNamespace(query="chair", kind="model", folder=None, folder_only=None,
                               online=False, limit=3)
        self.assertEqual(assets.find(args), [])
        model = self.base / "oak_chair.glb"
        model.touch()
        args.folder_only = self.base
        self.assertEqual([x["file"] for x in assets.find(args)], [str(model)])
        self.network.assert_not_called()

    def test_missing_and_external_model_dependencies(self):
        path = self.base / "model.gltf"
        for uri in ["missing.bin", "../other.bin", "%2e%2e/other.bin", "https://example.org/a"]:
            path.write_text(json.dumps({"asset": {"version": "2.0"},
                                        "buffers": [{"uri": uri, "byteLength": 8}]}))
            result = subprocess.run([sys.executable, "-B", str(SKILL / "scripts/assets.py"),
                                     "probe", str(path)], capture_output=True)
            if uri == "missing.bin":
                self.assertEqual(result.returncode, 2)
                self.assertEqual(json.loads(result.stdout)["missing_or_short"], [uri])
            else:
                self.assertEqual(result.returncode, 1)

    def test_partial_download_resume_and_integrity(self):
        data = {n: n.encode() for n in ("Diffuse", "Rough", "nor_gl")}
        records = {k: {"1k": {"jpg": {"size": len(v), "md5": hashlib.md5(v).hexdigest(),
                                      "url": f"https://dl.polyhaven.org/{k}.jpg"}}}
                   for k, v in data.items()}
        transfers = []

        def fetch(url, cap):
            if url == assets.API + "files/sample":
                return json.dumps(records).encode()
            key = Path(url).stem
            transfers.append(key)
            if key == "Rough" and transfers.count(key) == 1:
                raise TimeoutError("simulated interruption")
            return data[key]

        self.network.side_effect = fetch
        args = SimpleNamespace(kind="texture", key="sample", online=True, size="1k",
                               max_mib=1, out=self.base, prefer_png=False)
        dest = self.base / "sample-1k"
        with self.assertRaises(TimeoutError):
            assets.get(args)
        self.assertFalse(dest.exists())
        assets.get(args)
        self.assertEqual(transfers, ["Diffuse", "Rough", "Rough", "nor_gl"])
        self.assertEqual(assets.check(dest)["checked"], 3)
        with self.assertRaises(ValueError):
            assets.get(args)
        (dest / "Rough.jpg").write_bytes(b"damaged")
        with self.assertRaises(ValueError):
            assets.check(dest)


class Reviews(Scratch):
    def setUp(self):
        super().setUp()
        self.master = self.base / "shot.blend"
        self.master.write_bytes(b"fixture")
        self.project = Project(self.master)
        self.output = self.base / "Previews"

    def test_still_and_shot_files_present_under_one_version(self):
        previous = self.output / "v002" / "keep"
        previous.parent.mkdir(parents=True)
        previous.write_text("original")
        with self.project.review() as batch:
            for variant in "AB":
                batch.path("street", variant, frame=5).write_bytes(b"still")
                batch.path("street", variant).write_bytes(b"motion")
            self.assertFalse(batch.folder.exists())
        self.assertEqual(batch.folder, self.output / "v003")
        self.assertEqual(len(batch.files), 4)
        self.assertTrue(all(path.is_file() for path in batch.files))
        self.assertEqual({p.parent.name for p in batch.files}, {"Stills", "Shots"})
        self.assertEqual(previous.read_text(), "original")

    def test_incomplete_or_stale_review_stays_private(self):
        with self.assertRaises(ValueError), self.project.review() as batch:
            batch.path("street", "A").write_bytes(b"clip")
            batch.path("street", "B")
        with self.assertRaises(RuntimeError), self.project.review() as batch:
            batch.path("street").write_bytes(b"clip")
            self.master.write_bytes(b"changed by another session")
        self.assertFalse(list(self.output.iterdir()))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg unavailable")
    def test_encoder_keeps_only_complete_video(self):
        frame = bytes([20, 40, 60, 255]) * (64 * 32)
        target = self.base / "Тест видео/Кадр 01.mp4"
        with self.assertRaises(ValueError), preview(target, 64, 32, 24, 2) as put:
            put(0, frame)
        self.assertFalse(target.exists())
        with preview(target, 64, 32, 24, 2) as put:
            put(0, frame)
            put(1, frame)
        self.assertGreater(target.stat().st_size, 0)
        metadata = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                            "format_tags=comment", "-of", "json", str(target)])
        self.assertNotIn(b"Blender", metadata)

        # Keep the header and file size intact, destroy only the encoded frames.
        data = target.read_bytes()
        start = data.index(b"mdat") + 4
        with self.project.review() as batch:
            batch.path("broken").write_bytes(data[:start] + bytes(len(data) - start))
        broken, = batch.files
        self.assertEqual(broken.stat().st_size, len(data))
        with self.assertRaises(ValueError):
            verify_preview(broken, 64, 32, 24, 2)
        with self.assertRaises(FileExistsError), preview(target, 64, 32, 24, 2):
            pass
