"""Read-only estimates for a rigid assembly and one sampled motion event. SI units."""
from math import fsum, hypot, isfinite, ulp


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
