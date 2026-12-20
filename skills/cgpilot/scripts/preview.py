"""Encode captured RGBA8 frames with ffmpeg without launching a scene application."""
from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path
import errno
import json
import os
import subprocess as sp
import tempfile


def verify_preview(path, width, height, fps, count):
    """Check metadata and decode every frame of a silent preview. Playback is separate."""
    probe = sp.run(["ffprobe", "-v", "error", "-threads", "1", "-count_frames",
                    "-show_streams", "-of", "json", str(Path(path).absolute())],
                   capture_output=True, text=True)
    if probe.returncode or probe.stderr.strip():
        raise ValueError(f"Preview decode failed: {probe.stderr.strip()[:240]}")
    streams = json.loads(probe.stdout)["streams"]
    if len(streams) != 1 or streams[0]["codec_type"] != "video":
        raise ValueError("Expected one silent video track")
    video = streams[0]
    rate = Fraction(str(fps)).limit_denominator(100000)
    metadata = video["width"], video["height"], video.get("nb_frames")
    fps_ratio = video.get("avg_frame_rate", "0/0")
    if metadata != (width, height, str(count)) or fps_ratio == "0/0" or Fraction(fps_ratio) != rate:
        raise ValueError("Encoded size, frame count or rate differs")
    if video.get("nb_read_frames") != str(count):
        raise ValueError(f"Expected {count} decoded frames, got {video.get('nb_read_frames', 0)}")


@contextmanager
def preview(path, width, height, fps, count, *, bottom_up=True):
    """Yield put(index, rgba) with zero-based indices. Decode the silent MP4 before publishing."""
    target = Path(path).expanduser().absolute()
    rate = Fraction(str(fps)).limit_denominator(100000)
    if min(width,height,count,rate)<=0 or width%2 or height%2 or target.suffix.lower()!=".mp4":
        raise ValueError("use positive FPS and frame count, even dimensions, and .mp4")
    if target.exists() or target.is_symlink():
        raise FileExistsError(target)
    target.parent.mkdir(parents=True,exist_ok=True)
    filters = ("vflip," if bottom_up else "")+"scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
    cmd = ["ffmpeg","-v","error","-nostdin","-threads","1","-filter_threads","1",
           "-f","rawvideo","-pixel_format","rgba","-video_size",f"{width}x{height}",
           "-framerate",str(rate),"-i","pipe:0","-vf",filters,"-an","-c:v","libx264",
           "-threads","1","-preset","veryfast","-crf","15","-g",str(max(1,round(rate))),
           "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
           "-color_range","tv","-movflags","+faststart+write_colr","-metadata","comment=cgPilot viewport review"]
    index = 0
    with tempfile.TemporaryDirectory(dir=target.parent,prefix=".viewport-") as tmp:
        movie = Path(tmp)/"clip.mp4"
        proc = sp.Popen(cmd+[str(movie)],stdin=sp.PIPE)
        def put(seq,rgba):
            nonlocal index
            frame = memoryview(rgba).cast("B")
            if seq!=index or index>=count or frame.nbytes!=width*height*4:
                raise ValueError(f"expected frame {index} of {count}, {width*height*4} bytes")
            if proc.stdin.write(frame)!=frame.nbytes:
                raise OSError("short video pipe write")
            index+=1
        try:
            yield put
            if index!=count:
                raise ValueError(f"expected {count} frames, got {index}")
            proc.stdin.close()
            if proc.wait(timeout=60):
                raise RuntimeError("video encoder failed")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
            if not proc.stdin.closed:
                try:
                    proc.stdin.close()
                except OSError as exc:
                    # Windows may report EINVAL while flushing a pipe after cancellation.
                    if exc.errno not in (errno.EPIPE, errno.EINVAL):
                        raise
        verify_preview(movie, width, height, rate, count)
        os.link(movie,target)
