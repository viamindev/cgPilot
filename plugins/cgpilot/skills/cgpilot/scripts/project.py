"""Prepare a portable CG project and publish numbered media reviews."""
from contextlib import contextmanager
from pathlib import Path
import os
import re
import subprocess
import tempfile


BASE = ("Scenes", "Assets", "Previews")
OPTIONAL = ("References", "Assets/Models", "Assets/Textures", "Assets/Materials",
            "Assets/HDRIs", "Assets/Rigs", "Assets/Audio", "Assets/Plates",
            "Cache", "Renders", "Comp", "Exports", "Delivery", "Scripts")
TEMPLATE = Path(__file__).resolve().parents[1] / "assets/PROJECT.md"
SHOT_SECTIONS = ("References", "Cache", "Renders", "Comp", "Exports", "Scripts")
SHOT_PARTS = {
    "Renders": ("Beauty", "Passes"),
    "Comp": ("Projects", "Media", "Precomps", "Output"),
}


def _managed(root):
    note = root / "PROJECT.md"
    if note.is_symlink() or not note.is_file():
        return False
    with note.open("rb") as file:
        return b"<!-- cgPilot project layout v1 -->" in file.read(1024)


def project_root(value):
    """A name starts in the developer workspace. Use explicit paths to resume elsewhere."""
    path = Path(value).expanduser()
    if str(value) == path.name and path.name not in ("", ".."):
        workspace = Path.home() / "developer"
        if workspace.resolve() != Path.home().resolve() / "developer":
            raise ValueError(f"Redirected workspace. Supply the intended real path: {workspace}")
        path = workspace / path
    if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
        raise ValueError(f"Linked project root: {path}")
    return path.resolve()


def _check_destination(root):
    if root.is_relative_to(TEMPLATE.parents[1]):
        raise ValueError(f"Keep production outside the skill: {root}")
    if _managed(root):
        return
    if root == Path.cwd().resolve():
        raise ValueError(f"Choose a separate production directory: {root}")
    for parent in (root, *root.parents):
        git = parent / ".git"
        if git.exists() or git.is_symlink() or _managed(parent):
            raise ValueError(f"Choose a location outside the existing repository or project: {parent}")


def _protect(root):
    ignore = root / ".gitignore"
    if ignore.is_symlink() or (ignore.exists() and not ignore.is_file()):
        raise ValueError(f"Unexpected ignore file: {ignore}")
    rules = TEMPLATE.with_name("project-ignore.txt").read_bytes()
    existing = ignore.read_bytes() if ignore.exists() else b""
    markers = set(existing.splitlines())
    blocks = re.split(rb"(?m)(?=^# cgPilot )", rules)
    rules = b"".join(block for block in blocks if block and block.splitlines()[0] not in markers)
    if not rules:
        return
    # Personal overrides stay last. Replace atomically without following hard links.
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        staged = Path(tmp) / "rules"
        staged.write_bytes(rules + b"\n" + existing)
        staged.replace(ignore)


def prepare(root, include=(), *, shots=()):
    """Initialize a new project or extend a layout created by this helper."""
    root = project_root(root)
    _check_destination(root)
    note = root / "PROJECT.md"
    template = TEMPLATE.read_text(encoding="utf-8")
    if root.is_symlink() or note.is_symlink() or not set(include) <= set(OPTIONAL):
        raise ValueError("Use a local project root and supported sections.")
    if root.exists() and not _managed(root) and any(p.name not in (".DS_Store", ".gitignore") for p in root.iterdir()):
        raise ValueError("Existing project. Inspect its layout and keep its current paths.")
    directories = [*BASE, *include]
    if shots:
        if not set(include) <= set(SHOT_SECTIONS):
            raise ValueError("Select shot-specific sections only.")
        for shot in shots:
            if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", shot)
                    or re.fullmatch(r"CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9]|v[0-9]+|Edit", shot, re.I)):
                raise ValueError(f"Expected a portable shot ID: {shot}")
            for section in ("Scenes", "Previews", *include):
                folder = Path(section) / shot
                directories.append(folder)
                directories.extend(folder / part for part in SHOT_PARTS.get(section, ()))
    for name in directories:
        path = root / name
        if path.resolve() != path or (path.exists() and not path.is_dir()):
            raise ValueError(f"Unexpected directory target: {path}")
    root.mkdir(exist_ok=True, parents=True)
    _protect(root)
    if not note.exists():
        with note.open("x", encoding="utf-8") as out:
            out.write(template)
    for name in directories:
        (root / name).mkdir(parents=True, exist_ok=True)
    return root


def audit(root):
    """Report Git object storage and tracked production data without touching the index."""
    root = project_root(root)
    if not root.is_dir():
        raise ValueError(f"Unknown project: {root}")
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

    def git(*args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", root, *args],
                                       env=env, encoding="utf-8", errors="replace")

    repo = git("rev-parse", "--show-toplevel").strip()
    ignored = git("ls-files", "-ci", "--exclude-standard", "-z", "--", ".").split("\0")[:-1]
    tracked = git("ls-files", "--format=%(objectsize) %(path)", "-z", "--", ".")
    largest = []
    for entry in tracked.split("\0"):
        size, _, name = entry.partition(" ")
        if size.isdigit():
            largest.append((int(size), name))
    lines = [f"Git root: {repo}", git("count-objects", "-vH").strip(),
             f"Tracked despite ignore rules: {len(ignored)}", *ignored[:10],
             "Largest indexed files (bytes):"]
    lines.extend(f"{size} {name}" for size, name in sorted(largest, reverse=True)[:10])
    return "\n".join(lines)


def _stamp(path):
    if path.is_symlink():
        raise ValueError(f"Refusing a symbolic link: {path}")
    if not path.exists():
        return None
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"Expected a non-empty file: {path}")
    s = path.stat()
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns


class Project:
    """Create at the start of editing, after choosing the working file."""
    def __init__(self, path, *, root=None):
        p = Path(path).expanduser().absolute()
        if not p.suffix:
            raise ValueError("Select a native working file with an extension.")
        self.master = p.parent.resolve(strict=True) / p.name
        parent = self.master.parent
        if root is None:
            scenes = parent if parent.name == "Scenes" else parent.parent
            root = scenes.parent if scenes.name == "Scenes" and _managed(scenes.parent) else parent
        self.root = Path(root).expanduser().resolve(strict=True)
        self.master.relative_to(self.root)
        self._initial = _stamp(self.master)

    def relative(self, target):
        """Return a portable, scene-relative path to an existing project dependency."""
        path = (self.root / target).resolve(strict=True)
        path.relative_to(self.root)
        return Path(os.path.relpath(path, self.master.parent)).as_posix()

    def _unchanged(self):
        if _stamp(self.master) != self._initial:
            raise RuntimeError("The working file changed on disk. Reconcile edits first.")

    def save(self):
        """In Blender only. Save the active master or create a new file from an untitled session."""
        if self.master.suffix.lower() != ".blend":
            raise ValueError("Save this file in its native application.")
        import bpy
        self._unchanged()
        opened = Path(bpy.data.filepath).resolve() if bpy.data.filepath else None
        if opened != (self.master if self._initial else None):
            raise RuntimeError("The active file does not match the selected master.")
        backup = Path(str(self.master) + "1")
        if backup.is_symlink() or (backup.exists() and (not backup.is_file() or not self._initial)):
            raise ValueError("Unexpected backup destination")
        pref = bpy.context.preferences.filepaths
        old = pref.save_version
        try:
            if old != 1:
                pref.save_version = 1
            if opened:
                state = bpy.ops.wm.save_mainfile(check_existing=False)
            else:
                state = bpy.ops.wm.save_as_mainfile(filepath=str(self.master), check_existing=False)
        finally:
            if old != 1:
                pref.save_version = old
        if "FINISHED" not in state or Path(bpy.data.filepath).resolve() != self.master:
            raise RuntimeError("Blender did not save the selected master")
        previous = self._initial
        self._initial = _stamp(self.master)
        if self._initial is None or (previous and not backup.is_file()):
            raise RuntimeError("Check saved file and recovery copy")
        return self.master

    @contextmanager
    def review(self, *, scope=None):
        """Default to 'shots' in Scenes/<ID> and 'shared' elsewhere.

        Publish expected nonempty files. Verify media separately before exit.
        """
        self._unchanged()
        if self._initial is None:
            raise RuntimeError("Save the working scene first")
        root = self.root / "Previews"
        if root.is_symlink():
            raise ValueError("Previews must be local to the project")
        root.mkdir(exist_ok=True)
        parent = self.master.parent
        owner = parent.name if parent.parent == self.root / "Scenes" else None
        if scope is None:
            scope = "shots" if owner else "shared"
        if scope not in ("shared", "shots"):
            raise ValueError("Review scope must be 'shared' or 'shots'")
        shot_folders = {}
        for folder in root.iterdir():
            scene_dir = self.root / "Scenes" / folder.name
            if not scene_dir.is_dir():
                continue
            if folder.is_symlink() or scene_dir.is_symlink() or not folder.is_dir():
                raise ValueError(f"Unexpected shot folder: {folder}")
            shot_folders[folder.name] = folder
        if scope == "shots" and owner and owner not in shot_folders:
            raise ValueError(f"Prepare the shot folder before review: {owner}")
        versions = (int(p.name[1:]) for folder in (root, *shot_folders.values())
                    for p in folder.iterdir() if re.fullmatch(r"v[0-9]+", p.name, re.I))
        version = f"v{max(versions, default=0) + 1:03d}"
        with tempfile.TemporaryDirectory(prefix=".review-", dir=root) as tmp:
            batch = _Batch(Path(tmp), root, version, owner, shot_folders, scope)
            yield batch
            self._unchanged()
            batch.publish()


class _Batch:
    def __init__(self, stage, root, version, owner, shot_folders, scope):
        self._stage, self._root, self._files = stage, root, set()
        self._version_roots = (root, *shot_folders.values())
        self._shot_folders = shot_folders if scope == "shots" else None
        self._version = version
        anchor = shot_folders.get(owner) if scope == "shots" else root
        self.folder = anchor / version if anchor else None

    def path(self, shot, variant="", *, frame=None, ext=None):
        """Return a temporary output name. After publication use batch.files."""
        if not re.fullmatch(r"[\w-]+", shot) or variant not in ("", "A", "B", "C"):
            raise ValueError("Use a short shot ID and A, B, C or no variant")
        if frame is not None and type(frame) is not int:
            raise ValueError("Use an integer frame number")
        suffix = ("_" + variant if variant else "")
        if frame is not None:
            suffix += f"_f{frame:04d}"
        kind = "Stills" if frame is not None else "Shots"
        ext = ext or ("png" if frame is not None else "mp4")
        allowed = {"png","jpg","jpeg","exr","webp","tif","tiff"} if frame is not None else {"mp4","mov","webm"}
        if ext not in allowed:
            raise ValueError(f"Unsupported {kind} format")
        owner = self._root if self._shot_folders is None else self._shot_folders.get(shot)
        if owner is None:
            raise ValueError(f"Prepare the shot folder before review: {shot}")
        rel = owner.relative_to(self._root) / self._version / kind / f"{shot}_{self._version}{suffix}.{ext}"
        if rel in self._files:
            raise FileExistsError(rel)
        p = self._stage / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        self._files.add(rel)
        return p

    @property
    def files(self):
        return [self._root / rel for rel in sorted(self._files)]

    def publish(self):
        if not self._files:
            raise ValueError("Empty review")
        if self._stage.is_symlink() or any(p.is_symlink() for p in self._stage.rglob("*")):
            raise ValueError("Unexpected linked path in review")
        actual = {p.relative_to(self._stage) for p in self._stage.rglob("*") if p.is_file()}
        if actual != self._files or any(_stamp(self._stage/r) is None for r in actual):
            raise ValueError("Incomplete review or unexpected file")
        if self._root.is_symlink():
            raise ValueError("Previews must be local to the project")
        # A separate shot may have completed a different review while we staged.
        # Hold the version only during publication, never during a render.
        claim = self._root / (".publishing-" + self._version)
        claim.touch(exist_ok=False)
        try:
            self._publish_folders()
        finally:
            claim.unlink()

    def _publish_folders(self):
        for parent in self._version_roots:
            if parent.is_symlink():
                raise ValueError(f"Unexpected linked preview folder: {parent}")
            version = parent / self._version
            if version.exists() or version.is_symlink():
                raise FileExistsError(version)
        folders = sorted({p.parent.parent for p in self._files})
        moved = []
        try:
            for rel in folders:
                (self._stage / rel).rename(self._root / rel)
                moved.append(rel)
        except OSError:
            for rel in reversed(moved):
                (self._root / rel).rename(self._stage / rel)
            raise


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Prepare one CG project root")
    init.add_argument("root", help="Project name or explicit path")
    init.add_argument("--include", nargs="+", choices=OPTIONAL, default=())
    shot = commands.add_parser("shot", help="Prepare shot folders under one project root")
    shot.add_argument("root", help="Project name or explicit path")
    shot.add_argument("shots", nargs="+", metavar="ID")
    shot.add_argument("--include", nargs="+", choices=SHOT_SECTIONS, default=())
    report = commands.add_parser("audit", help="Inspect Git storage and tracked files")
    report.add_argument("root")
    args = parser.parse_args()
    try:
        if args.command == "audit":
            print(audit(args.root))
        else:
            print(prepare(args.root, args.include, shots=getattr(args, "shots", ())))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
