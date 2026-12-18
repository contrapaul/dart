"""Plastic barrier: a hollow-looking road barrier block. Concrete footing,
orange body with a rounded top, handle holes through the top ends, moulded
recesses on the front and back, a hazard stripe band, a filler cap."""
import math


def build(k):
    orange = k.mat("orange", k.ORANGE, "plastic")
    cream = k.mat("cream", k.CREAM, "plastic")
    footing = k.mat("footing", k.CONCRETE, "concrete")
    hazard = k.mat("hazard", k.ORANGE, "stripes", colour2=k.CREAM, axis="Y")

    # Concrete footing: the full 1.8 x 0.5 footprint, bottom at z 0.
    k.box("footing", (1.8, 0.5, 0.14), at=(0, 0, 0.07), mat=footing, bevel=0.03)

    # Body: front-view outline with rounded top corners, extruded along Y.
    def arc(cx, cz, r, a0, a1, n):
        return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                 cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
                for i in range(1, n + 1)]

    outline = [(-0.84, 0.10), (0.84, 0.10), (0.84, 0.80)]
    outline += arc(0.68, 0.80, 0.16, 0, 90, 6)
    outline += [(-0.68, 0.96)]
    outline += arc(-0.68, 0.80, 0.16, 90, 180, 6)
    body = k.prism("body", outline, 0.42, at=(0, 0, 0), mat=orange, bevel=0.015)

    # Handle holes through the body near the top, one at each end.
    for s in (-1, 1):
        k.cut(body, k.box(f"holecut{s}", (0.28, 0.7, 0.11), at=(s * 0.62, 0, 0.83), mat=orange, bevel=0.045))

    # Shallow moulded recesses on the front and back, with a cream panel in each.
    for s in (-1, 1):
        k.cut(body, k.box(f"recut{s}", (1.34, 0.12, 0.28), at=(0, s * 0.21, 0.60), mat=orange))
        k.box(f"panel{s}", (1.26, 0.055, 0.22), at=(0, s * 0.1775, 0.60), mat=cream, bevel=0.01)

    # Hazard stripe band wrapping the body.
    k.box("band", (1.68, 0.44, 0.14), at=(0, 0, 0.36), mat=hazard, bevel=0.02)

    # Filler cap on the rounded top, bringing the height to exactly 1.0 m.
    k.cyl("cap", 0.10, 0.08, at=(0, 0, 0.96), mat=cream, verts=16, bevel=0.015)

    # Bolts at the band ends, front and back.
    for s in (-1, 1):
        for t in (-1, 1):
            k.cyl(f"bolt{s}{t}", 0.03, 0.05, at=(t * 0.72, s * 0.225, 0.36),
                  rot=(90, 0, 0), mat=cream, verts=12)

    # Reflector plates low on the front and back.
    for s in (-1, 1):
        for t in (-1, 1):
            k.box(f"refl{s}{t}", (0.18, 0.04, 0.09), at=(t * 0.62, s * 0.225, 0.195),
                  mat=cream, bevel=0.01)

    # Ribs on the two ends, clear of the band.
    for t in (-1, 1):
        k.box(f"rib{t}", (0.05, 0.28, 0.32), at=(t * 0.855, 0, 0.62), mat=cream, bevel=0.01)
