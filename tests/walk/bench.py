"""Reproducible walk repair drill. Run in a separate directory with walk.bvh."""
import hashlib
import sys
import json
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
from PIL import Image, ImageDraw, ImageFont

SHA = "cf56db43157acc3d200b3d4215523f54d354a8926bea67e1f6c8031bd335ba7e"
SOURCE = "https://raw.githubusercontent.com/wspr/bvh-matlab/master/walk.bvh"
FPS = 30
FRAMES = [0, 7, 14, 21, 28, 35, 40, 42, 44, 49, 56, 63]
SIDES = ("Left", "Right")


STOP_SHA = "42516924eeb2d35c9bd5d866c0a8323c6b9c859e7f7517a594f2157747126cdf"
STOP_FRAMES = [20, 28, 34, 39, 43, 47, 50, 53, 56, 60, 65, 71]


def read_capture(path, *, stopping=False):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (STOP_SHA if stopping else SHA):
        raise ValueError("Check capture against the pinned source in README.md")
    lines = path.read_text().splitlines()
    # Skip the calibration pose only in the first capture.
    q = np.array([list(map(float, s.split())) for s in lines[lines.index("MOTION")+(3 if stopping else 4):] if s.strip()])
    pos, rot, stack = {}, {}, []
    i = 3
    for row in lines:
        a = row.split()
        if not a:
            continue
        if a[0] in ("ROOT", "JOINT", "End"):
            joint = a[1]
        elif a[0] == "{":
            stack.append(joint)
        elif a[0] == "}":
            stack.pop()
        elif a[0] == "OFFSET":
            offset = np.array(a[1:], float)
        elif a[0] == "CHANNELS":
            r = Rotation.from_euler("".join(c[0] for c in a[-3:]), q[:, i:i+3], degrees=True)
            i += 3
            if len(stack) == 1:
                pos[joint], rot[joint] = q[:, :3], r
            else:
                parent = stack[-2]
                pos[joint] = pos[parent] + rot[parent].apply(offset)
                rot[joint] = rot[parent] * r
    return pos


def read_walk(path):
    return {k: v[12:332:4] for k, v in read_capture(path).items()}


def read_stop(path, advance=0):
    """Shift the braking phase. Sample whole poses at 120 Hz to preserve limb lengths."""
    raw = read_capture(path, stopping=True)
    names = dict(Hips="hip", Spine="abdomen", Spine1="chest", Neck="neck", Head="head")
    for side in SIDES:
        for joint, native in zip(("Arm", "ForeArm", "Hand", "UpLeg", "Leg", "Foot"),
                                 ("Shldr", "ForeArm", "Hand", "Thigh", "Shin", "Foot")):
            names[side+joint] = side[0].lower()+native
    frames = np.arange(72)
    ramp = np.sin(np.pi * np.clip((frames-16)/55, 0, 1))**2
    indices = np.rint(4*(frames + (advance-6)*ramp)).astype(int)
    return {key: raw[name][indices]/6 + [9.5, 0, 0] for key, name in names.items()}


def length(x):
    return np.linalg.norm(x, axis=1, keepdims=True)


def unit(x):
    return x / length(x)


def pose(ref, lift=0, sway=1, swing=1, pole=0):
    # Offset a retargeted pelvis. Preserve foot tracks and segment lengths with two-link IK.
    offset = np.zeros_like(ref["Hips"])
    x = ref["Hips"][:, 0]
    offset[:, 0] = (x - gaussian_filter1d(x, 11)) * (0.32*sway - 1)
    offset[:, 1] = -1.05 + lift
    out = {k: v + offset for k, v in ref.items()}
    for side in SIDES:
        hip, knee, foot, toe = (side+s for s in ("UpLeg", "Leg", "Foot", "ToeBase"))
        out[foot], out[toe] = ref[foot], ref[toe]
        delta = out[foot] - out[hip]
        direction, dist = unit(delta), length(delta)
        a, b = length(ref[knee]-ref[hip]), length(ref[knee]-ref[foot])
        along = (a*a - b*b + dist*dist)/(2*dist)
        if np.any(along > a + 1e-6):
            raise ValueError("Unreachable ankle. Reduce the correction.")
        bend = ref[knee] - ref[hip]
        axis = unit(bend - direction*(bend*direction).sum(axis=1, keepdims=True))
        if side == "Right":
            pulse = np.exp(-0.5*((np.arange(len(x))-42)/0.9)**2)
            axis = Rotation.from_rotvec(direction*np.deg2rad(28 + pole)*pulse[:, None]).apply(axis)
        out[knee] = out[hip] + direction*along + axis*np.sqrt(np.maximum(0, a*a-along*along))
        shoulder = ref[side+"Arm"]
        arm = ref[side+"ForeArm"] - shoulder
        angle = np.arctan2(-arm[:, 2], -arm[:, 1])
        turn = Rotation.from_euler("x", (angle-angle.mean())[:, None]*(0.43*swing-1))
        for end in ("ForeArm", "Hand"):
            out[side+end] = out[side+"Arm"] + turn.apply(ref[side+end]-shoulder)
    return out


def draw(draw, p, f, cx, ground, scale, rear):
    def xy(k):
        x, y, z = p[k][f]
        u = 10.1-x if rear else z-p["Hips"][f, 2]
        return (round(cx+u*scale), round(ground-y*scale))
    def dot(pt, r, color):
        x,y = pt
        draw.ellipse((x-r,y-r,x+r,y+r),fill=color)
    def chain(names, width, color):
        pts = [xy(k) for k in names]
        w = max(1, round(width*scale))
        draw.line(pts, fill=color, width=w)
        for pt in pts:
            dot(pt,w//2,color)
    for side, color in zip(SIDES, ("#6786aa","#f5b87e")):
        chain([side+s for s in ("UpLeg","Leg","Foot","ToeBase") if side+s in p], 0.82, color)
        if side == "Left":
            chain(["LeftUpLeg", "RightUpLeg"], 1.15, "#ecede9")
            chain(["Hips","Spine","Spine1","Neck","Head"], 1.45,"#ecede9")
            chain(["LeftArm","RightArm"],1.1,"#ecede9")
            dot(xy("Head"),round(1.42*scale),"#ecede9")
        chain([side+s for s in ("Arm","ForeArm","Hand")],0.65,color)
    dot(xy("Hips"),round(scale*0.52),"#fb6351")


def image(cases, frames):
    w, h = 185, 302
    img = Image.new("RGB", (w*len(frames), len(cases)*h*2+42), "#121922")
    pen = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=20)
    for i,f in enumerate(frames):
        pen.text((i*w+16,10), f"f{f:02d}", fill="#cad4de", font=font)
        for j,(label,p) in enumerate(cases.items()):
            for view in range(2):
                top = 42 + (view*len(cases)+j)*h
                y = top+h-17
                pen.line((w*i,y,w*(i+1),y), fill="#55606d",width=2)
                pen.line((w*i,top,w*i,y),fill="#2c3643")
                pen.text((w*i+9,top+6), label, font=font,fill="#9aabbe")
                draw(pen,p,f,w*i+93,y,9.7,view)
    return img


def scores(ref, p):
    def rms(delta):
        return round(float(np.sqrt(np.mean(np.sum(delta**2, axis=-1)))), 5)

    def errors(suffix):
        return np.stack([p[s+suffix]-ref[s+suffix] for s in SIDES])

    hips = p["Hips"]-ref["Hips"]
    return {
        "hip_lateral": rms(hips[:, :1]),
        "hip_vertical": rms(hips[:, 1:2]),
        "knees": rms(errors("Leg")),
        "right_knee_peak": round(float(length(errors("Leg")[1]).max()), 5),
        "wrist_relative_to_shoulder": rms(errors("Hand")-errors("Arm")),
        "feet": rms(errors("Foot")),
    }


if __name__ == "__main__":
    if "--stop" in sys.argv:
        source = Path("stop.bvh")
        target = read_stop(source, advance=6)
        trials = {"REF": target, "INPUT": read_stop(source)}
        for name in sys.argv[1:]:
            if name != "--stop":
                trials[Path(name).stem] = read_stop(source, **json.loads(Path(name).read_text()))
        for i in [0, 6]:
            image(trials, STOP_FRAMES[i:i+6]).save(f"stop{i}.png")
        print(json.dumps({k: scores(target, v) for k, v in trials.items()}, indent=2))
        sys.exit()
    ref = read_walk(Path("walk.bvh"))
    restored = pose(ref, lift=1.05, sway=1/0.32, swing=1/0.43, pole=-28)
    assert len(ref["Hips"]) == 80 and not any(scores(ref, restored).values())
    cases = {"REF": ref, "INPUT": pose(ref)}
    for name in sys.argv[1:]:
        cases[Path(name).stem] = pose(ref, **json.loads(Path(name).read_text()))
    for i in [0,6]:
        image(cases, FRAMES[i:i+6]).save(f"sheet{i}.png")
    print(json.dumps({k: scores(ref, v) for k, v in cases.items()}, indent=2))
