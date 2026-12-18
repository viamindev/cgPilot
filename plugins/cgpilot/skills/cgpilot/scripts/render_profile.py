"""Compare a project baseline with native settings from any renderer."""
from math import isclose


def compare(baseline, shot):
    """Report only the baseline's controls. Leave scene and project data untouched."""
    engine = baseline.get("renderer")
    if not engine or shot.get("renderer") != engine:
        raise ValueError("Choose a baseline for this exact renderer and version.")
    changes = {}
    for key, target in baseline.items():
        current = shot.get(key)
        if isinstance(target, float) and isinstance(current, (int, float)):
            if isclose(current, target, rel_tol=1e-6):
                continue
        if current != target:
            changes[key] = (current, target)
    return changes
