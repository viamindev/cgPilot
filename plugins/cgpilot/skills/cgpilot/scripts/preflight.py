"""Read-only checks on measured samples. Keys identify the affected item or frame."""
from math import isclose, isfinite
from pathlib import Path
import re


def weights(vertices, tolerance=1e-5):
    """Map vertex IDs to active deform weights only. Exclude masks and rigid bindings."""
    issues = {}
    for vertex, values in vertices.items():
        values = tuple(values)
        if not values or not all(0 <= w <= 1 for w in values):
            issues[vertex] = "missing or invalid influence"
        elif not isclose(sum(values), 1, abs_tol=tolerance, rel_tol=0):
            issues[vertex] = f"sum {sum(values):g}"
    return issues


def ranges(samples, limits):
    """Check measured local angles or signed surface gaps in matching units."""
    issues = {}
    for key, (low, high) in limits.items():
        value = samples.get(key)
        if value is None or not isfinite(value):
            issues[key] = "missing measurement"
        elif not low <= value <= high:
            issues[key] = f"{value:g} outside [{low:g}, {high:g}]"
    return issues


def missing_files(expected):
    """Supply the planned paths, including handles. This checks presence only."""
    return [p for p in expected if not Path(p).is_file() or not Path(p).stat().st_size]


def maps(sizes, minimum):
    """Actual and minimum pixel sizes by map or tile ID."""
    return [key for key, (w, h) in minimum.items()
            if key not in sizes or sizes[key][0] < w or sizes[key][1] < h]


# Channel suffixes and names that hold data instead of light, across common renderers.
DATA = ("depth", "z", "vector", "motion", "position", "normal", "uv", "index", "crypto", "id")


def _is_data(channel):
    words = re.split(r"[^a-z0-9]+", channel.lower())
    return any(word == key or (len(key) > 2 and word.startswith(key)) for word in words for key in DATA)


def channels(header, required):
    """Compare EXR channel names and pixel types with the plan: HALF color, HALF or FLOAT data.

    Cryptomatte hashes need FLOAT. Name custom data channels after their content.
    """
    issues = {key: "missing" for key in required if key not in header}
    for key, dtype in header.items():
        crypto = any(part.startswith("crypto") for part in key.lower().split("."))
        allowed = ("FLOAT",) if crypto else ("HALF", "FLOAT") if _is_data(key) else ("HALF",)
        if dtype not in allowed:
            issues[key] = dtype
    return issues


def overlaps(first, second, *, tolerance=0.0):
    """Separating-axis test on a candidate triangle pair in one space. Contact counts."""
    from math import hypot

    def cross(a, b):
        x, y, z = a
        u, v, w = b
        return y*w - z*v, z*u - x*w, x*v - y*u

    def axes(face):
        if len(face) != 3 or any(len(p) != 3 or not all(map(isfinite, p)) for p in face):
            raise ValueError("Expected three finite XYZ points")
        edges = [tuple(a - b for a, b in zip(face[i], face[i-1])) for i in range(3)]
        normal = cross(edges[0], edges[1])
        if not any(normal):
            raise ValueError("Degenerate triangle")
        # In-plane axes also separate coplanar faces.
        return edges, [normal, *(cross(normal, edge) for edge in edges)]

    if not isfinite(tolerance) or tolerance < 0:
        raise ValueError("Expected a finite nonnegative tolerance")
    left, a = axes(first)
    right, b = axes(second)
    for axis in a + b + [cross(u, v) for u in left for v in right]:
        margin = tolerance * hypot(*axis)
        x, y = ([sum(i * j for i, j in zip(p, axis)) for p in face] for face in (first, second))
        if max(x) + margin < min(y) or max(y) + margin < min(x):
            return False
    return True
