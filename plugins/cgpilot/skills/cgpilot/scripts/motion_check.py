"""Read-only assembly, weight transfer and motion estimates in SI units."""
from math import dist, fsum, hypot, isclose, isfinite, ulp


def _number(value):
    if isinstance(value, (bool, str, bytes)) or value is None:
        raise ValueError("Supply finite numbers in SI units.")
    try:
        value = float(value)
    except (TypeError, OverflowError) as error:
        raise ValueError("Supply finite numbers in SI units.") from error
    if not isfinite(value):
        raise ValueError("Supply finite numbers in SI units.")
    return value


def _vector(xyz):
    try:
        values = tuple(_number(x) for x in xyz)
    except TypeError as error:
        raise ValueError("Expected three coordinates in one common frame.") from error
    if len(values) != 3:
        raise ValueError("Expected three coordinates in one common frame.")
    return values


def _mass(part):
    if "mass_kg" in part:
        if "density_kg_m3" in part or "volume_m3" in part:
            raise ValueError("Choose one mass source per part.")
        mass = _number(part["mass_kg"])
    else:
        density = _number(part.get("density_kg_m3"))
        volume = _number(part.get("volume_m3"))
        if density <= 0 or volume <= 0:
            raise ValueError("Density and material volume must be positive.")
        mass = _number(density * volume)
    if mass <= 0:
        raise ValueError("Each physical part needs positive mass.")
    return mass


def mass_properties(parts, *, gravity_m_s2, pivot_m=None, axis=None):
    """Sum parts at one pose. Central moments use axes parallel to the specified axis.

    With a pivot and axis, offset_inertia_kg_m2 is the point-mass contribution.
    The full axial moment stays unknown until every central moment is supplied.
    """
    parts = list(parts)
    gravity = _number(gravity_m_s2)
    if not parts or gravity < 0:
        raise ValueError("Provide parts and a nonnegative gravity magnitude.")
    masses = [_mass(p) for p in parts]
    centers = [_vector(p["center_m"]) if "center_m" in p else None for p in parts]
    central = [_number(p["central_inertia_kg_m2"]) if "central_inertia_kg_m2" in p else None
               for p in parts]
    if any(i is not None and i < 0 for i in central):
        raise ValueError("Moments of inertia must be nonnegative.")
    total = fsum(masses)
    center = offset = inertia = None
    if None not in centers:
        center = tuple(fsum(m * c[i] for m, c in zip(masses, centers)) / total for i in range(3))
    if pivot_m is not None or axis is not None:
        if center is None or pivot_m is None or axis is None:
            raise ValueError("An axial estimate needs a pivot, axis and every part center.")
        pivot, direction = _vector(pivot_m), _vector(axis)
        length = hypot(*direction)
        if not length:
            raise ValueError("The rotation axis must have a direction.")
        u, v, w = (d / length for d in direction)

        def distance_squared(c):
            x, y, z = (a - b for a, b in zip(c, pivot))
            return (y*w - z*v)**2 + (z*u - x*w)**2 + (x*v - y*u)**2

        offset = fsum(m * distance_squared(c) for m, c in zip(masses, centers))
        if None not in central:
            inertia = offset + fsum(central)
    return dict(mass_kg=total, weight_n=total * gravity, center_m=center,
                offset_inertia_kg_m2=offset, inertia_kg_m2=inertia)


def _cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w - z*v, z*u - x*w, x*v - y*u


def _supports(names):
    if not isinstance(names, (list, tuple)) or not all(isinstance(n, str) and n.strip() for n in names):
        raise ValueError("List the supports or drives at each sample. Use [] for free flight.")
    return list(names)


def dynamics(parts, supports, *, first, fps, gravity_m_s2, basis, patches=None):
    """Estimate a point-mass system at every frame in a fixed world frame.

    Each part is (positive relative mass, trace of XYZ centers in metres).
    Forces exclude gravity. Moments are about the moving mass center, excluding
    spin inside each part. Supports are observations, never a force split.
    For each sample supply None or (plane Z, contact XY points) in patches.
    Use a patch only under the single-plane assumptions of support_point.
    """
    rate, gravity = _number(fps), _vector(gravity_m_s2)
    if rate <= 0 or type(first) is not int or not isinstance(basis, str) or not basis.strip():
        raise ValueError("Give the first frame, positive fps and the mass and support basis.")
    tracks = [(_number(m), [_vector(q) for q in track]) for m, track in parts]
    supports = [_supports(names) for names in supports]
    count = len(supports)
    patches = [None]*count if patches is None else list(patches)
    if len(patches) != count:
        raise ValueError("Align contact patches to the full shot.")
    if not tracks or count < 3 or any(m <= 0 or len(path) != count for m, path in tracks):
        raise ValueError("Align positive masses, centers and supports for at least three frames.")
    total = fsum(m for m, _ in tracks)
    weights = [m / total for m, _ in tracks]

    def weighted(vectors):
        return tuple(fsum(w*x for w, x in zip(weights, axis)) for axis in zip(*vectors))

    result = []
    for i, support in enumerate(supports):
        positions = [path[i] for _, path in tracks]
        center = weighted(positions)
        row = dict(center_m=center, supports=support, velocity_m_s=None, force_n_kg=None,
                   angular_momentum_m2_s=None, torque_nm_kg=None)
        if 0 < i < count-1:
            velocity, acceleration = [], []
            for _, path in tracks:
                triples = list(zip(path[i-1], path[i], path[i+1]))
                velocity.append(tuple((c-a) * rate / 2 for a, _, c in triples))
                acceleration.append(tuple(((c-b)-(b-a))*rate**2 for a, b, c in triples))
            row["velocity_m_s"] = weighted(velocity)
            row["force_n_kg"] = tuple(a-g for a, g in zip(weighted(acceleration), gravity))
            if len(tracks) > 1:
                arms = [tuple(x-y for x, y in zip(q, center)) for q in positions]
                row["angular_momentum_m2_s"] = weighted(map(_cross, arms, velocity))
                row["torque_nm_kg"] = weighted(map(_cross, arms, acceleration))
        if patches[i] is not None:
            if not support:
                raise ValueError("A contact patch requires an observed support.")
            plane, patch = patches[i]
            row["gap_m"] = support_gap(row, patch, plane_z_m=plane)
        result.append(row)
    return dict(frames=[first, first+count-1], fps=rate, basis=basis, gravity_m_s2=gravity,
                segments=len(tracks), intervals=_intervals(result, first, rate, gravity), samples=result)


def _intervals(rows, first, rate, gravity):
    """Locate review frames for every support change, including unpowered motion."""
    intervals = []
    for i, row in enumerate(rows):
        frame = first+i
        supports = sorted(row["supports"])
        if not intervals or intervals[-1]["supports"] != supports:
            intervals.append(dict(first=frame, supports=supports))
        current = intervals[-1]
        current["last"] = frame
        if not 0 < i < len(rows)-1:
            continue
        force = row["force_n_kg"]
        center = row["center_m"]
        approach = dist(rows[i-1]["center_m"], center)
        departure = dist(center, rows[i+1]["center_m"])
        values = dict(acceleration_m_s2=hypot(*(f+g for f, g in zip(force, gravity))),
                      braking_m_s2=max(0., (approach-departure)*rate**2),
                      force_n_kg=hypot(*force))
        if row["torque_nm_kg"] is not None:
            values["torque_nm_kg"] = hypot(*row["torque_nm_kg"])
        if row.get("gap_m") is not None:
            values["gap_m"] = row["gap_m"]
        for key, value in values.items():
            if key not in current or value > current[key]["value"]:
                current[key] = dict(frame=frame, value=value)
    return intervals


def support_point(row, *, plane_z_m):
    """Equivalent reaction point on one horizontal plane with positive normal load.

    Use only if that plane supplies the entire non-gravity wrench and no roll or
    pitch couple. The estimate omits local spin. Never mix a seat, feet and hands.
    """
    if row["force_n_kg"] is None or row["torque_nm_kg"] is None:
        return None
    fx, fy, fz = _vector(row["force_n_kg"])
    if fz <= 0:
        return None
    tx, ty, _ = _vector(row["torque_nm_kg"])
    x, y, z = _vector(row["center_m"])
    plane = _number(plane_z_m)
    return (x + ((plane-z)*fx - ty)/fz, y + ((plane-z)*fy + tx)/fz, plane)


def support_gap(row, patch_xy_m, *, plane_z_m):
    """Distance outside the convex hull of sampled contact points, under support_point's assumptions.

    Zero means this particular test found no contradiction. It cannot certify grip,
    friction, or distribution of pressure. A point or line contact is also valid.
    """
    points = sorted({(_number(x), _number(y)) for x, y in patch_xy_m})
    if not points:
        raise ValueError("Supply the observed contact patch on one horizontal plane.")
    reaction = support_point(row, plane_z_m=plane_z_m)
    if reaction is None:
        return None

    def turn(a, b, p):
        return (b[0]-a[0])*(p[1]-a[1]) - (b[1]-a[1])*(p[0]-a[0])

    def chain(ordered):
        result = []
        for p in ordered:
            while len(result) > 1 and turn(result[-2], result[-1], p) <= 0:
                result.pop()
            result.append(p)
        return result[:-1]

    x, y = reaction[:2]
    if len(points) == 1:
        return hypot(x-points[0][0], y-points[0][1])
    hull = chain(points) + chain(reversed(points))
    edges = list(zip(hull, hull[1:] + hull[:1]))
    if len(hull) >= 3 and all(turn(a, b, reaction) >= 0 for a, b in edges):
        return 0.

    def distance(a, b):
        dx, dy = b[0]-a[0], b[1]-a[1]
        u, v = x-a[0], y-a[1]
        t = min(1., max(0., (u*dx + v*dy)/(dx*dx + dy*dy)))
        return hypot(u-t*dx, v-t*dy)

    return min(distance(a, b) for a, b in edges)


def validate_dynamics(data, *, articulated=False):
    """Check coverage and finite evidence. A reviewer judges support, effort and timing."""
    if not isinstance(data, dict) or not isinstance(data.get("basis"), str) or not data["basis"].strip():
        raise ValueError("Describe the mass estimate and observed supports.")
    first, last = data["frames"]
    rows, segments = data["samples"], data["segments"]
    if (type(first) is not int or type(last) is not int or _number(data["fps"]) <= 0
            or not isinstance(rows, list) or len(rows) < 3 or len(rows) != last-first+1
            or type(segments) is not int or segments < (2 if articulated else 1)):
        raise ValueError("Check frame range, rate, sample count and segment coverage.")
    gravity = _vector(data["gravity_m_s2"])
    rate = _number(data["fps"])
    centers = [_vector(row["center_m"]) for row in rows]
    for i, row in enumerate(rows):
        _supports(row["supports"])
        if row.get("gap_m") is not None and (not row["supports"] or _number(row["gap_m"]) < 0):
            raise ValueError(f"Invalid support distance at frame {first+i}.")
        if 0 < i < len(rows)-1:
            speed = _vector(row["velocity_m_s"])
            force = _vector(row["force_n_kg"])
            for a, b, c, v, f, g in zip(*centers[i-1:i+2], speed, force, gravity):
                if not (isclose(v, (c-a)*rate/2, abs_tol=1e-7)
                        and isclose(f, ((c-b)-(b-a))*rate**2-g, abs_tol=1e-6)):
                    raise ValueError(f"Motion and force disagree at frame {first+i}.")
            if segments > 1:
                _vector(row["angular_momentum_m2_s"])
                _vector(row["torque_nm_kg"])
    if data["intervals"] != _intervals(rows, first, rate, gravity):
        raise ValueError("Refresh support intervals and peak frames from the current motion.")


def response(support_m, free_local_m, *, fps):
    """Measure one isolated event on one axis, starting in the resting pose.

    Use equally spaced world positions at the support and matching local positions
    of the free point in the moving support frame. The signed peak gap compares
    the first absolute peaks. It cannot establish causality or artistic quality.
    """
    support = [_number(x) for x in support_m]
    free = [_number(x) for x in free_local_m]
    rate = _number(fps)
    if rate <= 0 or len(support) < 3 or len(support) != len(free):
        raise ValueError("Supply two aligned traces of at least three samples and a positive rate.")
    second = [(c - b) - (b - a) for a, b, c in zip(support, support[1:], support[2:])]
    offsets = [x - free[0] for x in free]
    drive = max(range(len(second)), key=lambda i: abs(second[i]))
    peak = max(range(len(offsets)), key=lambda i: abs(offsets[i]))
    # Ignore roundoff from subtracting nearly equal positions during steady travel.
    delta = second[drive]
    if abs(delta) <= 8 * ulp(max(map(abs, support))):
        delta = 0.
    gap = (peak - (drive + 1)) / rate if delta and offsets[peak] else None
    return dict(acceleration_m_s2=delta * rate**2, peak_offset_m=offsets[peak],
                peak_gap_s=gap, end_offset_m=offsets[-1],
                end_velocity_m_s=(free[-1] - free[-2]) * rate)


def compare_tracks(reference, candidate, *, first=0):
    """Compare aligned XYZ samples in common units. Negative span delta means less travel."""
    ref, trial = [list(map(_vector, points)) for points in (reference, candidate)]
    if len(ref) < 2 or len(ref) != len(trial):
        raise ValueError("Align at least two samples per track at the same FPS.")
    errors = [dist(a, b) for a, b in zip(ref, trial)]

    def span(axis):
        return max(axis) - min(axis)

    return dict(rms=hypot(*errors) / len(errors)**0.5,
                peak_frame=first + errors.index(max(errors)),
                span_delta=[span(b) - span(a) for a, b in zip(zip(*ref), zip(*trial))])
