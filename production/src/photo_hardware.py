"""Automotive-Lab hardware used by the W116."""
import numpy as np, cv2
def text_shape(label, width, height):
    import manifold3d as m

    # A compact vector stencil made from the requested characters. No
    # photographic colour, glyph recognition or vehicle-specific text.
    img = np.zeros((220, 1600), np.uint8)
    cv2.putText(img, label, (10, 168), cv2.FONT_HERSHEY_SIMPLEX, 5, 255, 13, cv2.LINE_8)
    contours, tree = cv2.findContours(img, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        raise ValueError("No visible characters on number plate")
    full = np.concatenate(contours).reshape(-1, 2).astype(float)
    origin = (full.max(0) + full.min(0)) * 0.5
    scale = min(0.73 * width / np.ptp(full[:, 0]), 0.70 * height / np.ptp(full[:, 1]))
    shapes = []
    for i, contour in enumerate(contours):
        poly = cv2.approxPolyDP(contour, 0.88, True).reshape(-1, 2)
        if len(poly) < 3:
            continue
        path = (poly - origin) * [scale, -scale]
        if (cv2.contourArea(path.astype("f"), oriented=True) > 0) != (tree[0, i, 3] < 0):
            path = path[::-1]
        shapes.append(path.copy())
    return m.CrossSection(shapes)


def outlets(specs, dims):
    import manifold3d as m

    length, width, height = dims
    for spec in specs:
        y, z, r = float(spec["y_mm"]), float(spec["z_mm"]), float(spec["diameter_mm"]) * 0.5
        inset = float(spec.get("inset_mm", 0.014 * length))
        if not (
            0.04 * height < z < 0.39 * height
            and 9 < r < 0.068 * height
            and abs(y) + r < 0.47 * width
            and 0 <= inset < 0.09 * length
            and z > r
        ):
            raise ValueError("Invalid exhaust observation")
        # A short open tip, a closed inner end and a hanger into the underside.
        span = 0.084 * length
        outer = m.Manifold.cylinder(span, r, r, 56)
        lip = m.Manifold.cylinder(0.21 * r, 1.048 * r, 1.015 * r, 56).translate((0, 0, span - 0.21 * r))
        bore = m.Manifold.cylinder(0.81 * span, 0.876 * r, 0.903 * r, 56).translate((0, 0, 0.21 * span))
        pipe = (outer + lip - bore).rotate((0, 90, 0)).translate((length - inset - span, y, z))
        # Follow an upward exhaust bend into the underside, leaving a
        # rolled hollow outlet with an unbroken circular cross-section.
        rise = 0.45 * height - z
        run = 0.051 * length
        slope = np.degrees(np.arctan2(-run, rise))
        bend = (
            m.Manifold.cylinder(np.hypot(run, rise), r, r, 48)
            .rotate((0, slope, 0))
            .translate((length - inset - 0.935 * span, y, z))
        )
        elbow = m.Manifold.sphere(r, 32).translate((length - inset - 0.935 * span, y, z))
        yield pipe + bend + elbow

