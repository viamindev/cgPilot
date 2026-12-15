"""One working Blender file, one Blender undo copy, numbered media batches."""
from contextlib import contextmanager
from pathlib import Path
import re
import tempfile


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
    def __init__(self, path):
        p = Path(path).expanduser().absolute()
        if p.suffix.lower() != ".blend":
            raise ValueError("Select the working .blend")
        self.master = p.parent.resolve(strict=True) / p.name
        self._initial = _stamp(self.master)

    def _unchanged(self):
        if _stamp(self.master) != self._initial:
            raise RuntimeError("The working .blend changed on disk. Reconcile edits first.")

    def save(self):
        """In Blender only. Save the active master or create a new file from an untitled session."""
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
    def review(self):
        """Stage a single user-visible review. Earlier versions are immutable."""
        self._unchanged()
        if self._initial is None:
            raise RuntimeError("Save the working scene first")
        root = self.master.parent / "Previews"
        if root.is_symlink():
            raise ValueError("Previews must be local to the project")
        root.mkdir(exist_ok=True)
        last = max((int(p.name[1:]) for p in root.iterdir()
                    if re.fullmatch(r"v[0-9]+", p.name, re.I)), default=0)
        final = root / f"v{last + 1:03d}"
        with tempfile.TemporaryDirectory(prefix=".review-", dir=root) as tmp:
            batch = _Batch(Path(tmp) / "media", final)
            yield batch
            self._unchanged()
            batch.publish()


class _Batch:
    def __init__(self, stage, final):
        self._stage, self.folder = stage, final
        self._files = set()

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
        rel = Path(kind) / f"{shot}_{self.folder.name}{suffix}.{ext}"
        if rel in self._files:
            raise FileExistsError(rel)
        p = self._stage / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        self._files.add(rel)
        return p

    @property
    def files(self):
        return [self.folder / rel for rel in sorted(self._files)]

    def publish(self):
        if not self._files:
            raise ValueError("Empty review")
        if self.folder.exists() or self.folder.is_symlink():
            raise FileExistsError(self.folder)
        if self._stage.is_symlink() or any(p.is_symlink() for p in self._stage.rglob("*")):
            raise ValueError("Unexpected linked path in review")
        actual = {p.relative_to(self._stage) for p in self._stage.rglob("*") if p.is_file()}
        if actual != self._files or any(_stamp(self._stage/r) is None for r in actual):
            raise ValueError("Incomplete review or unexpected file")
        self._stage.rename(self.folder)
