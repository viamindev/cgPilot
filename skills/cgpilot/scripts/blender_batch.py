"""Run one bounded Blender batch from the shell: code, a camera snapshot and a reference compare.

Talks to the MCP for Blender addon socket (default 127.0.0.1:9876) next to any MCP client,
so a client without a code mode can still edit, render and compare in one tool call.

    python3 blender_batch.py ping
    python3 blender_batch.py launch Scenes/SH010.blend
    python3 blender_batch.py run edit.py --snap Cache/try.png --compare References/ref.jpg
    python3 blender_batch.py snap Cache/try.png --engine cycles --size 960 --samples 16
    python3 blender_batch.py compare References/ref.jpg Cache/try.png Cache/try_vs_ref.png
    python3 blender_batch.py sheet Cache/variants.png Cache/a.png Cache/b.png Cache/c.png
"""
import argparse
import json
import math
import os
import platform
import re
import shutil
import socket
import subprocess as sp
import sys
import time
from pathlib import Path

HOST = os.environ.get("BLENDER_HOST", "127.0.0.1")
PORT = int(os.environ.get("BLENDER_PORT", "9876"))
SCRIPTS = Path(__file__).resolve().parent


class BlenderError(RuntimeError):
    pass


def send(command, params=None, *, host=HOST, port=PORT, timeout=600):
    """Send one addon command and return its result. Raises BlenderError with the addon's message."""
    with socket.create_connection((host, port), timeout=10) as sock:
        sock.settimeout(timeout)
        sock.sendall(json.dumps({"type": command, "params": params or {}}).encode())
        data, reply = b"", None
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            data += chunk
            try:
                reply = json.loads(data.decode())
                break
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue
    if reply is None:
        raise BlenderError("Blender closed the connection without a complete reply")
    if reply.get("status") == "error":
        raise BlenderError(reply.get("message", "unknown Blender error"))
    return reply.get("result", {})


def listening(host=HOST, port=PORT):
    try:
        with socket.create_connection((host, port), timeout=1):
            return True
    except OSError:
        return False


def run_code(code, **kw):
    """Execute Python in the live Blender with the skill's scripts importable. Returns stdout."""
    prelude = f"import sys\nif {str(SCRIPTS)!r} not in sys.path: sys.path.insert(0, {str(SCRIPTS)!r})\n"
    return send("execute_code", {"code": prelude + code}, **kw).get("result", "")


def snap_code(out, engine=None, size=768, samples=None, camera=None):
    """Render the scene camera to `out` at a reduced size and restore every setting."""
    return f"""
import bpy, os
sc = bpy.context.scene
r = sc.render
cam = bpy.data.objects.get({camera!r}) if {camera!r} else sc.camera
assert cam is not None, "No scene camera"
img = r.image_settings
saved = dict(engine=r.engine, x=r.resolution_x, y=r.resolution_y, pct=r.resolution_percentage,
             path=r.filepath, cam=sc.camera)
# media_type comes first: Blender 5 offers only the formats of the current type.
saved_image = [(k, getattr(img, k)) for k in ("media_type", "file_format", "color_mode", "color_depth") if hasattr(img, k)]
cyc = getattr(sc, "cycles", None)
saved_samples = cyc.samples if cyc else None
try:
    if {engine!r}:
        # Blender 4.2 to 4.5 call EEVEE BLENDER_EEVEE_NEXT.
        known = {{e.identifier for e in r.bl_rna.properties["engine"].enum_items}}
        eevee = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in known else "BLENDER_EEVEE"
        r.engine = {{"cycles": "CYCLES", "eevee": eevee, "workbench": "BLENDER_WORKBENCH"}}.get({engine!r}, {engine!r})
    if cyc and {samples!r}:
        cyc.samples = {samples!r}
    longest = max(r.resolution_x, r.resolution_y)
    r.resolution_percentage = max(1, min(100, round(100 * {size} / longest)))
    sc.camera = cam
    if hasattr(img, "media_type"):
        img.media_type = "IMAGE"
    img.file_format = "PNG"
    r.filepath = os.path.abspath(bpy.path.abspath({str(out)!r}))
    os.makedirs(os.path.dirname(r.filepath), exist_ok=True)
    bpy.ops.render.render(write_still=True)
    print("SNAP", r.filepath, r.engine, round(r.resolution_x * r.resolution_percentage / 100), "x",
          round(r.resolution_y * r.resolution_percentage / 100))
finally:
    r.engine, r.resolution_x, r.resolution_y = saved["engine"], saved["x"], saved["y"]
    r.resolution_percentage, r.filepath = saved["pct"], saved["path"]
    sc.camera = saved["cam"]
    for key, value in saved_image:
        setattr(img, key, value)
    if cyc and saved_samples is not None:
        cyc.samples = saved_samples
"""


def compare(reference, image, out, height=540):
    """Write reference | image at one height to `out` and a 50% overlay beside it. Needs ffmpeg."""
    if not shutil.which("ffmpeg"):
        raise BlenderError("compare needs ffmpeg on PATH")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    overlay = out.with_name(out.stem + "_overlay" + out.suffix)
    ff = ["ffmpeg", "-v", "error", "-y", "-i", str(reference), "-i", str(image), "-frames:v", "1"]
    sp.run(ff[:-2] + ["-filter_complex", f"[0:v]scale=-2:{height},setsar=1[a];[1:v]scale=-2:{height},setsar=1[b];"
           "[a][b]hstack", *ff[-2:], str(out)], check=True)
    sp.run(ff[:-2] + ["-filter_complex", f"[0:v]scale=-2:{height},setsar=1,format=rgb24[a];"
           "[1:v][a]scale2ref[b0][a2];[b0]format=rgb24[b];[a2][b]blend=all_mode=average", *ff[-2:], str(overlay)], check=True)
    return out, overlay


def sheet(images, out, size=1280, columns=None):
    """Tile two or more images in reading order, `size` pixels on the longest side. Needs ffmpeg."""
    if not shutil.which("ffmpeg"):
        raise BlenderError("sheet needs ffmpeg on PATH")
    if len(images) < 2:
        raise BlenderError("sheet needs two or more images")
    out = Path(out)
    if out.resolve() in {Path(p).resolve() for p in images}:
        raise BlenderError("sheet would overwrite one of its inputs. Choose another output name.")
    out.parent.mkdir(parents=True, exist_ok=True)
    columns = min(columns or math.ceil(math.sqrt(len(images))), len(images))
    # The first image sets the cell shape. Others keep their own shape inside it.
    width, height = _image_size(images[0])
    ratio = size / max(width * columns, height * math.ceil(len(images) / columns))
    w, h = max(1, int(width * ratio)), max(1, int(height * ratio))
    cells = [f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,"
             f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=rgb24[v{i}]" for i in range(len(images))]
    layout = "|".join(f"{i % columns * w}_{i // columns * h}" for i in range(len(images)))
    tiles = "".join(f"[v{i}]" for i in range(len(images)))
    graph = ";".join(cells) + f";{tiles}xstack=inputs={len(images)}:layout={layout}:fill=black"
    inputs = [arg for path in images for arg in ("-i", str(path))]
    sp.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", graph, "-frames:v", "1", str(out)], check=True)
    return out


def _image_size(path):
    found = sp.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                    "-of", "csv=p=0:s=x", str(path)], capture_output=True, text=True, check=True).stdout
    width, height = found.split()[0].split("x")[:2]
    return int(width), int(height)


def launch(blend=None, wait=90, host=HOST, port=PORT):
    """Open Blender (with a file if given) and wait for the addon's server and the file to load."""
    path = str(Path(blend).expanduser().absolute()) if blend else None
    if listening(host, port):
        return "already listening" + _loaded_note(path, host, port)
    target = [path] if path else []
    # Start the binary with the file in argv. `open -a Blender file` can drop the file and leave
    # Blender on the default scene, so macOS also runs the bundle's executable directly.
    sp.Popen([blender_bin(), *target], start_new_session=True,
             stdin=sp.DEVNULL, stdout=sp.DEVNULL, stderr=sp.DEVNULL)
    end = time.monotonic() + wait
    while time.monotonic() < end:
        if listening(host, port) and (not path or Path(_current_file(host, port) or "") == Path(path)):
            return "listening" + (f" {path}" if path else "")
        time.sleep(1)
    if listening(host, port):
        raise BlenderError(f"Blender is listening but has {_current_file(host, port)!r} open, not {path!r}")
    raise BlenderError(f"No addon server on {host}:{port} after {wait}s. Enable MCP for Blender and "
                       "its auto-start preference, or press Connect once.")


def blender_bin():
    """BLENDER_BIN, else the Blender executable: on macOS inside BLENDER_APP or the installed app bundle."""
    if os.environ.get("BLENDER_BIN"):
        return os.environ["BLENDER_BIN"]
    if platform.system() == "Windows":
        found = shutil.which("blender.exe")
        if found:
            return found
        base = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Blender Foundation"
        installs = [exe for exe in base.glob("Blender */blender.exe") if exe.is_file()]
        if installs:
            return str(max(installs, key=lambda exe: tuple(map(int, re.findall(r"\d+", exe.parent.name)))))
        raise BlenderError("Set BLENDER_BIN to the full path of blender.exe.")
    if platform.system() != "Darwin":
        return shutil.which("blender") or "blender"
    apps = [os.environ["BLENDER_APP"]] if os.environ.get("BLENDER_APP") else []
    try:
        apps += sp.run(["mdfind", "kMDItemCFBundleIdentifier == 'org.blenderfoundation.blender'"],
                       capture_output=True, text=True, timeout=10).stdout.split("\n")
    except (OSError, sp.SubprocessError):
        pass
    apps += ["/Applications/Blender.app", str(Path.home() / "Applications/Blender.app")]
    for app in filter(None, apps):
        exe = Path(app) / "Contents/MacOS/Blender"
        if exe.is_file():
            return str(exe)
    raise BlenderError("Blender.app not found. Set BLENDER_BIN to the Blender executable.")


def _current_file(host=HOST, port=PORT):
    try:
        out = send("execute_code", {"code": "import bpy\nprint(bpy.data.filepath)"}, host=host, port=port, timeout=10)
    except (OSError, BlenderError):
        return None
    return str(out.get("result", "")).strip()


def _loaded_note(path, host=HOST, port=PORT):
    if not path:
        return ""
    current = _current_file(host, port)
    return "" if Path(current or "") == Path(path) else f"; open file is {current!r}, not {path!r}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ping")
    p = sub.add_parser("launch"); p.add_argument("blend", nargs="?"); p.add_argument("--wait", type=int, default=90)
    snap_args = argparse.ArgumentParser(add_help=False)
    snap_args.add_argument("--engine", help="cycles, eevee or workbench; default: scene engine")
    snap_args.add_argument("--size", type=int, default=768, help="longest side in pixels")
    snap_args.add_argument("--samples", type=int)
    snap_args.add_argument("--camera")
    p = sub.add_parser("run", parents=[snap_args])
    p.add_argument("file", nargs="?", default="-", help="Python file, or - for stdin")
    p.add_argument("-c", "--code")
    p.add_argument("--snap", help="render the camera to this PNG after the code succeeds")
    p.add_argument("--compare", help="reference image to place beside the snapshot")
    p = sub.add_parser("snap", parents=[snap_args]); p.add_argument("out")
    p.add_argument("--compare")
    p = sub.add_parser("compare"); p.add_argument("reference"); p.add_argument("image"); p.add_argument("out")
    p.add_argument("--height", type=int, default=540)
    p = sub.add_parser("sheet"); p.add_argument("out"); p.add_argument("images", nargs="+")
    p.add_argument("--size", type=int, default=1280, help="longest side in pixels")
    p.add_argument("--columns", type=int)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "ping":
            print(json.dumps(send("ping")))
        elif a.cmd == "launch":
            print(launch(a.blend, a.wait))
        elif a.cmd == "compare":
            print(*compare(a.reference, a.image, a.out, a.height))
        elif a.cmd == "sheet":
            print("SHEET", sheet(a.images, a.out, a.size, a.columns))
        else:
            if a.cmd == "run":
                code = a.code if a.code is not None else (sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8-sig"))
                print(run_code(code), end="")
            out = a.out if a.cmd == "snap" else a.snap
            if out:
                out = str(Path(out).expanduser().absolute())
                print(run_code(snap_code(out, a.engine, a.size, a.samples, a.camera)), end="")
                if a.compare:
                    print("COMPARE", *compare(a.compare, out, Path(out).with_name(Path(out).stem + "_vs_ref.png")))
    except (BlenderError, OSError, sp.CalledProcessError) as e:
        print(f"blender_batch: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
