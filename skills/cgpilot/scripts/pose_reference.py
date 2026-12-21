"""Optional single-person video analysis. Coordinates are projected pixels.

Use a separate Python environment with mediapipe and opencv-contrib-python.
Get a Pose Landmarker .task from https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker
Alternatively use --backend rtmpose with rtmlib, CPU onnxruntime, and a local
RTMPose HALPE-26 SimCC .onnx. Crop one person. Exclude hidden joints explicitly.
Raw scores differ between models and do not establish visibility.
Run on an upright local clip. Crop in original pixels. Output uses relative media
timestamps in ms. Null means excluded, missing or below threshold. Check side swaps.
Use tracks(frames, joint, anchor) with motion_check.compare_tracks on matched
projections and timestamps. Z is padding. Never infer pressure or depth.
Review possible_repeat_indices against the previous frame. For steady profiles,
--facing right --stride-ms N marks extrema only. N is one same-foot cycle.
Check adjacent frames for contact. Compare smooth(frames) separately. Keep media
and results in project cache."""
import argparse
from contextlib import contextmanager
from statistics import median
import json
import math
from pathlib import Path


def indices(starts):
    parts = ("shoulder", "elbow", "wrist", "hip", "knee", "ankle", "heel", "toe")
    return {f"{side}_{part}": start + offset for part, start in zip(parts, starts)
            for offset, side in enumerate(("left", "right"))}


JOINTS = indices((11, 13, 15, 23, 25, 27, 29, 31))
HALPE = indices((5, 7, 9, 11, 13, 15, 24, 20))


def halpe_joints(points, scores, crop, threshold):
    """RTMPose HALPE-26 in crop pixels. Keep the big toe and raw SimCC score."""
    if len(points) != 26 or len(scores) != 26:
        raise ValueError("Expected HALPE-26 output. Check model and skeleton.")
    x, y, w, h = crop
    result = dict.fromkeys(HALPE)
    for name, i in HALPE.items():
        u, v = map(float, points[i])
        score = float(scores[i])
        if math.isfinite(score) and score >= threshold and 0 <= u < w and 0 <= v < h:
            result[name] = [round(x+u, 3), round(y+v, 3), round(score, 5)]
    return result


def joints(points, crop, threshold):
    x, y, w, h = crop
    result = dict.fromkeys(JOINTS)
    if points:
        for name, i in JOINTS.items():
            p = points[i]
            score = min(p.visibility or 0, p.presence or 0)
            if score >= threshold and 0 <= p.x < 1 and 0 <= p.y < 1:
                result[name] = [round(x+w*p.x, 3), round(y+h*p.y, 3), round(score, 4)]
    return result


def timeline(seconds):
    start, prev = None, -1
    for value in seconds:
        if value is None or not math.isfinite(value):
            raise ValueError("Missing video timestamp.")
        if start is None:
            start = value
        ms = round((value-start)*1000)
        if ms <= prev:
            raise ValueError("Presentation times must increase at millisecond resolution.")
        yield ms
        prev = ms


def tracks(frames, joint, anchor):
    """Yield start index and contiguous projected offsets. Match by frame time."""
    run = []
    for i, frame in enumerate(frames):
        a, b = frame["joints"].get(joint), frame["joints"].get(anchor)
        if a and b:
            run.append((a[0]-b[0], a[1]-b[1], 0))
        else:
            if len(run) >= 2:
                yield i-len(run), run
            run = []
    if len(run) >= 2:
        yield len(frames)-len(run), run


def smooth(frames):
    """Three-frame symmetric filter. Keep gaps, edges and uneven times untouched."""
    from copy import deepcopy
    result = deepcopy(frames)
    for i in range(1, len(frames)-1):
        a, b, c = frames[i-1:i+2]
        if abs(a["ms"] + c["ms"] - 2*b["ms"]) > 1:
            continue
        for key, point in b["joints"].items():
            prev, nxt = a["joints"][key], c["joints"][key]
            if prev and point and nxt:
                result[i]["joints"][key][:2] = [
                    (prev[j] + 2*point[j] + nxt[j])/4 for j in (0, 1)]
    return result


def cadence_flags(frames, differences):
    """Second index of a near-repeat amid motion. A deliberate hold can qualify."""
    if len(differences) != len(frames)-1:
        raise ValueError("Supply one mean luma difference per frame pair.")
    flags = []
    for i, d in enumerate(differences):
        if d < 1:
            moving = [v for v in differences[max(0, i-4):i+5] if v >= 1]
            if len(moving) >= 2 and d < .1*median(moving):
                flags.append(i+1)
    return flags


def gait_cues(frames, facing, stride_ms):
    """Profile review cues only. Look for heel-forward and toe-back extrema."""
    if facing not in ("left", "right") or stride_ms <= 0:
        raise ValueError("Supply screen direction and a positive same-foot stride duration.")
    times = [f["ms"] for f in frames]
    steps = [b-a for a, b in zip(times, times[1:])]
    if not steps:
        return []
    if min(steps) <= 0:
        raise ValueError("Frame times must increase.")
    period = median(steps)
    radius = max(1, round(stride_ms / (5*period)))
    cues = []
    for side in ("left", "right"):
        for marker, sign in (("heel", 1), ("toe", -1)):
            direction = sign if facing == "right" else -sign
            previous = None
            for start, run in tracks(frames, side+"_"+marker, side+"_hip"):
                values = [direction*p[0] for p in run]
                for i in range(radius, len(run)-radius):
                    v = values[i]
                    if v <= 0 or v <= max(values[i-radius:i]) or v < max(values[i+1:i+radius+1]):
                        continue
                    idx = start+i
                    if max(steps[idx-radius:idx+radius]) <= 1.5*period:
                        cue = dict(side=side, marker=marker, index=idx, ms=times[idx])
                        if previous and abs((times[idx]-previous["ms"])/stride_ms - 1) > .35:
                            previous["check_spacing"] = cue["check_spacing"] = True
                        cues.append(cue)
                        previous = cue
    return sorted(cues, key=lambda cue: cue["index"])


@contextmanager
def detector(args, backend):
    if backend == "rtmpose":
        path = args.model.resolve(strict=True)  # RTMLib otherwise tries to download
        if not path.is_file() or path.suffix.lower() != ".onnx":
            raise ValueError("Supply a local HALPE-26 ONNX file.")
        import onnxruntime as ort
        ort.disable_telemetry_events()
        from rtmlib import RTMPose

        engine = RTMPose(str(path), backend="onnxruntime", device="cpu")
        _, channels, h, w = engine.session.get_inputs()[0].shape
        if channels != 3 or (w, h) not in ((192, 256), (288, 384)):
            raise ValueError("Expected 192x256 or 288x384 RTMPose input.")
        engine.model_input_size = (w, h)

        def detect(rgb, ms, crop):
            points, scores = engine(rgb)
            return halpe_joints(points[0], scores[0], crop, args.threshold)

        yield detect
        return

    import mediapipe as mp
    vision = mp.tasks.vision
    options = vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=args.model.read_bytes()),
        running_mode=vision.RunningMode.VIDEO, num_poses=1)
    with vision.PoseLandmarker.create_from_options(options) as model:
        def detect(rgb, ms, crop):
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            poses = model.detect_for_video(image, ms).pose_landmarks
            return joints(poses[0] if poses else [], crop, args.threshold)

        yield detect


def extract(args):
    import cv2
    from itertools import tee

    backend = getattr(args, "backend", "mediapipe")
    excluded = getattr(args, "exclude", [])
    rows, differences, previous = [], [], None
    capture = cv2.VideoCapture(str(args.video.resolve(strict=True)), cv2.CAP_FFMPEG)

    def decode():
        while capture.grab():
            ok, image = capture.retrieve()
            if not ok:
                raise ValueError("Video decode failed.")
            yield image, capture.get(cv2.CAP_PROP_POS_MSEC)/1000

    try:
        if not capture.isOpened() or capture.get(cv2.CAP_PROP_ORIENTATION_META):
            raise ValueError("Supply a readable upright video with no rotation metadata.")
        decoded, timed = tee(decode())
        stamps = timeline(t for _, t in timed)
        with detector(args, backend) as detect:
            for (frame, _), ms in zip(decoded, stamps):
                if not rows:
                    height, width = frame.shape[:2]
                    crop = args.crop or (0, 0, width, height)
                    x, y, w, h = crop
                    if min(x, y) < 0 or min(w, h) <= 0 or x+w > width or y+h > height:
                        raise ValueError("Crop outside decoded video.")
                if frame.shape[:2] != (height, width):
                    raise ValueError("Export a constant-size upright clip first.")
                rgb = cv2.cvtColor(frame[y:y+h, x:x+w], cv2.COLOR_BGR2RGB)
                thumb = cv2.resize(rgb, (96, 144), interpolation=cv2.INTER_AREA)
                gray = cv2.cvtColor(thumb, cv2.COLOR_RGB2GRAY)
                if previous is not None:
                    differences.append(cv2.mean(cv2.absdiff(gray, previous))[0])
                previous = gray
                points = detect(rgb, ms, crop)
                for name in excluded:
                    points[name] = None
                rows.append(dict(ms=ms, joints=points))
    finally:
        capture.release()
    if not rows:
        raise ValueError("No video frames.")
    metric = "SimCC score" if backend == "rtmpose" else "min(visibility,presence)"
    return dict(width=width, height=height, crop=crop, threshold=args.threshold,
                backend=backend, excluded=excluded,
                possible_repeat_indices=cadence_flags(rows, differences),
                coordinates=f"source pixels, x right, y down, {metric}", frames=rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("video", "model", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--crop", type=int, nargs=4, metavar=("X", "Y", "W", "H"))
    parser.add_argument("--threshold", type=float, default=.5)
    parser.add_argument("--backend", choices=("mediapipe", "rtmpose"), default="mediapipe")
    parser.add_argument("--exclude", nargs="+", default=[], choices=JOINTS, metavar="JOINT",
                        help="Mask joints throughout the clip, e.g. left_elbow left_wrist")
    parser.add_argument("--facing", choices=("left", "right"), help="Screen direction for steady profile walking")
    parser.add_argument("--stride-ms", type=int, help="Approximate same-foot cycle in ms, for review cues only")
    args = parser.parse_args(argv)
    if bool(args.facing) != (args.stride_ms is not None) or (args.facing and args.stride_ms <= 0):
        parser.error("Use --facing with a positive --stride-ms.")
    if args.output.exists():
        raise FileExistsError(args.output)
    if not 0 < args.threshold <= 1:
        parser.error("Use a threshold in (0, 1].")
    try:
        data = extract(args)
    except ImportError as exc:
        parser.error(f"{exc}. See --help for the optional {args.backend} environment.")
    except (ValueError, FileNotFoundError) as exc:
        parser.error(str(exc))
    if args.facing:
        data["profile"] = dict(facing=args.facing, stride_ms=args.stride_ms,
                               review_cues=gait_cues(data["frames"], args.facing, args.stride_ms))
    with args.output.open("x", encoding="utf-8") as file:
        json.dump(data, file, allow_nan=False)
    frames = data["frames"]
    found = sum(any(f["joints"].values()) for f in frames)
    print(f"{found}/{len(frames)} frames with usable joints")
    if data["possible_repeat_indices"]:
        print(f"Inspect {len(data['possible_repeat_indices'])} possible repeated pairs before judging timing.")
    return int(not found)


if __name__ == "__main__":
    raise SystemExit(main())
