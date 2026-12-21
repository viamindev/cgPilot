"""Optional second pass on paired 3D captures. Keep visual-only trials separate."""
import json
import sys
from pathlib import Path

import bench

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/cgpilot/scripts"))
from motion_check import compare_tracks


def errors(ref, trial):
    tracks = {"Hips": None}
    for side in bench.SIDES:
        tracks.update({side+"Leg": None, side+"Foot": None, side+"Hand": side+"Arm"})

    def points(p, name, anchor):
        return p[name] if not anchor else p[name] - p[anchor]

    return {name: compare_tracks(points(ref, name, anchor), points(trial, name, anchor))["rms"]
            for name, anchor in tracks.items()}


def refine(ref, evaluate, controls, steps):
    """One bounded sweep. Keep a change only if all protected tracks hold."""
    controls = controls.copy()
    best = errors(ref, evaluate(**controls))
    for key, (step, low, high) in steps.items():
        start = controls[key]
        for offset in (-2, -1, 1, 2):
            trial = dict(controls, **{key: min(high, max(low, start + step*offset))})
            try:
                score = errors(ref, evaluate(**trial))
            except ValueError:  # unreachable ankle
                continue
            if (all(score[k] <= best[k] + 1e-10 for k in best)
                    and any(score[k] < best[k] - 1e-10 for k in best)):
                controls, best = trial, score
    return controls


WALK = dict(lift=(0.025, -0.5, 1.05), sway=(0.5, 0, 4), swing=(0.3, 0, 4), pole=(2, -40, 40))
STOP = dict(advance=(1, -8, 8))


if __name__ == "__main__":
    path = Path(sys.argv[1])
    controls = json.loads(path.read_text())
    if set(controls) == {"advance"}:
        def evaluate(advance):
            return bench.read_stop(Path("stop.bvh"), advance)
        result = refine(evaluate(6), evaluate, controls, STOP)
    else:
        target = bench.read_walk(Path("walk.bvh"))
        result = refine(target, lambda **kw: bench.pose(target, **kw), controls, WALK)
    print(json.dumps(result))
