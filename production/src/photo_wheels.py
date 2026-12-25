"""Automotive-Lab parametric wheel surfaces for the W116."""
import numpy as np
def stitch(first, second):
    """Triangulate concentric rings with potentially different sample counts."""
    m, n = len(first), len(second)
    if m == n:
        a, b = first, np.roll(first, -1)
        c, d = second, np.roll(second, -1)
        return np.vstack((np.column_stack((a, b, c)), np.column_stack((b, d, c))))
    i = j = 0
    faces = []
    while i < m or j < n:
        if (i + 1) * n <= (j + 1) * m:
            faces.append((first[i % m], first[(i + 1) % m], second[j % n]))
            i += 1
        else:
            faces.append((first[i % m], second[(j + 1) % n], second[j % n]))
            j += 1
    return np.array(faces)


def wheel_skin(index, path, theta, turn, ax, track, sign, R, tyre, pattern, reading):
    """Build a closed wheel face, sidewalls and crown on the existing shaft."""
    points, faces = [], []
    # Both angular phases are in the side photograph's pixel convention.
    vents = pattern["apertures"]
    rays = pattern["central_rays"]
    fraction = pattern["rim_fraction"]
    a, b = pattern["slot_band"]
    ring = pattern["centre_ring"]
    samples = max(192, min(480, vents * 20))
    n = pattern["grooves"]
    repeats_per_turn = round(2 * np.pi * R / pattern["tread_pitch_mm"])

    def angles(count):
        return theta + turn * 2 * np.pi * np.arange(count) / count

    def add(radius, depth, t):
        nonlocal index, path
        radius = np.broadcast_to(radius, t.shape)
        depth = np.broadcast_to(depth, t.shape)
        arr = np.column_stack((ax + radius * np.cos(t), sign * (track * 0.5 + depth), R - radius * np.sin(t)))
        points.append(arr)
        ids = index + np.arange(len(arr))
        faces.append(stitch(path, ids))
        index += len(ids)
        path = ids

    # Transition from the axle to the back plate and then the tyre shoulder.
    # Keep the first ring on the same ordered loop as the measured cut.
    t = angles(samples)
    for r, q in [
        (0.225, -0.485),
        (0.27, -0.477),
        (0.42, -0.435),
        (0.57, -0.424),
        (0.65, -0.464),
        (0.72, -0.49),
        (0.80, -0.50),
        (0.86, -0.497),
        (0.906, -0.476),
        (0.95, -0.445),
        (0.983, -0.395),
        (0.995, -0.355),
    ]:
        add(R * r, tyre * q, t)
    # Grooves are optional observations. Only vary the tread when specified.
    u = angles(max(256, 8 * repeats_per_turn) if n else samples)
    count = n * 12 + 8 if n else 8
    if n:
        centres = np.linspace(-0.245, 0.245, n) if n > 1 else np.zeros(1)
        zigzag = 0.021 * np.arcsin(np.sin(u * repeats_per_turn)) / (np.pi / 2)
    for q in np.linspace(-0.337, 0.337, count + 1):
        d = 0
        if n:
            distance = abs(q - centres[:, None] - zigzag).min(0)
            d = np.clip((min(0.037, 0.21 / n) - distance) / 0.020, 0, 1) * min(6.5, R * 0.017)
        add(R * (1 - 0.003 * (abs(q) / 0.337) ** 6) - d, tyre * q, u)
    for r, q in [
        (0.995, 0.355),
        (0.982, 0.394),
        (0.95, 0.446),
        (0.91, 0.48),
        (0.86, 0.496),
        (0.80, 0.5),
        (0.74, 0.498),
        (0.7, 0.49),
        (0.655, 0.465),
        (0.63, 0.44),
        (0.60, 0.425),
    ]:
        if r > fraction + 0.028:
            add(R * r, tyre * q, t)
    # Rolled lip, bead and dished face. Scale every ring to the measured rim.
    rim = R * fraction
    for r, q in [
        (1.025, 0.427),
        (1.012, 0.409),
        (1.002, 0.437),
        (0.997, 0.47),
        (0.986, 0.48),
        (0.971, 0.475),
        (0.965, 0.455),
        (0.949, 0.425),
        (0.931, 0.408),
        (0.906, 0.399),
    ]:
        add(rim * r, q * tyre, t)

    def measured_phase(key, count):
        item = reading and reading[key]
        return item["phase"] if item and item["count"] == count else 0.0

    angular = measured_phase("outer", vents)
    symbol = measured_phase("centre", rays)
    cap = np.clip(a - 0.095, 0.26, 0.67) if vents else 0.55
    # Include samples at the boundaries so the rim does not soften narrow edges.
    edges = [a, b, cap, cap - 0.028, cap + 0.033, cap + 0.052, ring, 0.891]
    locations = np.unique(
        np.r_[
            np.linspace(0.016, 0.9, 56),
            np.round((np.asarray(edges)[:, None] + np.array([-0.017, -0.009, 0, 0.009, 0.017])).ravel(), 5),
        ]
    )
    locations = locations[(locations > 0.008) & (locations <= 0.9)]
    locations = locations[np.r_[True, np.diff(locations) > 0.003]]
    # The first ring on the sloping dish is behind the rolled lip.
    for r in locations[::-1]:
        q = np.interp(
            r,
            [
                0,
                cap - 0.06,
                cap - 0.027,
                cap - 0.013,
                cap,
                cap + 0.014,
                cap + 0.032,
                cap + 0.054,
                cap + 0.078,
                0.88,
                0.90,
            ],
            [0.626, 0.568, 0.577, 0.584, 0.58, 0.532, 0.512, 0.507, 0.464, 0.445, 0.407],
        )
        delta = np.zeros_like(t)
        if vents:
            # Rounded oblong pockets. The bottom remains closed to the axle.
            gap = np.abs((t - angular) * vents / (2 * np.pi) + 0.5)
            gap = np.abs(gap % 1 - 0.5)
            radial = (r - (a + b) * 0.5) / (0.5 * (b - a))
            level = ((gap / 0.346) ** 6 + radial**4) ** 0.25
            delta += np.interp(
                level, [0, 0.65, 0.79, 0.965, 1.085, 1.22], [-0.145, -0.145, -0.138, -0.028, 0.008, 0]
            )
        if rays:
            diff = np.abs((t - symbol + np.pi / rays) % (2 * np.pi / rays) - np.pi / rays)
            width = 0.017 + 0.068 * np.clip(1 - r / ring, 0, 1)
            spoke = np.clip(1 - r * np.sin(diff) / width, 0, 1) * np.clip((ring - r) / 0.025, 0, 1)
            delta += 0.031 * np.clip(1 - abs(r - ring) / 0.020, 0, 1) + 0.044 * spoke
        add(rim * r, tyre * (q + delta), t)
    points.append(np.array([[ax, sign * (track * 0.5 + tyre * (0.626 + (0.044 if rays else 0))), R]]))
    faces.append(np.column_stack([path, np.roll(path, -1), np.full(len(path), index)]))
    return np.vstack(points), np.vstack(faces)


