"""Build the portable Windows release asset from a clean checkout."""
import argparse
import hashlib
import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
MAIN = """import runpy
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

if sys.version_info < (3, 11):
    sys.exit("Install Python 3.11 or newer from https://www.python.org/downloads/windows/")
with tempfile.TemporaryDirectory() as folder:
    with ZipFile(sys.argv[0]) as package:
        package.extractall(folder)
    runpy.run_path(str(Path(folder) / "install.py"), run_name="__main__")
"""


def build(target):
    files = [ROOT / "install.py", ROOT / "LICENSE"]
    for pattern in ("agents/cgpilot_*.toml", "agents/cgpilot-*.md", "skills/cgpilot/**/*"):
        files.extend(p for p in ROOT.glob(pattern) if p.is_file() and
                     p.suffix in {".md", ".py", ".txt", ".yaml", ".toml"} and "__pycache__" not in p.parts)
    with ZipFile(target, "x") as archive:
        def add(name, data):
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data.replace(b"\r\n", b"\n"))

        add("__main__.py", MAIN.encode())
        for path in sorted(files, key=lambda p: p.relative_to(ROOT).as_posix()):
            add(path.relative_to(ROOT).as_posix(), path.read_bytes())
    print(hashlib.sha256(target.read_bytes()).hexdigest(), target)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
