"""Play dome: a squashed half dome painted in bright beach ball sections, on a
concrete base band, with three round crawl holes at ground level and climbing
holds stuck on the outside."""

import math


def build(k):
    R = 2.5          # dome radius
    TOP = 2.0        # dome height (z of the apex)
    BAND = 0.15      # concrete base band height
    HOLE_R = 0.6     # crawl hole radius, 1.2 m tall, from the ground up

    teal = k.mat("teal", k.TEAL, "plastic", wear=0.3)
    orange = k.mat("orange", k.ORANGE, "plastic", wear=0.3)
    lilac = k.mat("lilac", k.WALL_LILAC, "plastic", wear=0.3)
    cream = k.mat("cream", k.CREAM, "plastic", wear=0.3)
    conc = k.mat("conc", k.CONCRETE, "concrete")
    lime = k.mat("lime", k.LIME, "plastic")
    red = k.mat("red", k.RED, "plastic")

    # The dome: a sphere squashed to half dome height, cut flat at the band top.
    dome = k.sphere("dome", R, at=(0, 0, 0), scale=(1, 1, TOP / R), segments=16,
                    lunes=[teal, orange, lilac, cream, teal, orange, lilac, cream])
    k.cut(dome, k.box("cut_low", (7, 7, 3), at=(0, 0, BAND - 1.5)))

    # Three crawl holes, one facing +Y, 120 degrees apart. Cutters run from the
    # centre out past the wall, so each hole is a full tunnel.
    for i, az in enumerate((90, 210, 330)):
        a = math.radians(az)
        at = (1.7 * math.cos(a), 1.7 * math.sin(a), HOLE_R)
        k.cut(dome, k.cyl(f"hole{i}", HOLE_R, 3.4, at=at, rot=(0, 90, az), verts=16))

    # Concrete base band the dome stands on, cut by the same holes.
    band = k.cyl("band", R, BAND, at=(0, 0, BAND / 2), mat=conc, verts=24, bevel=0.02)
    for i, az in enumerate((90, 210, 330)):
        a = math.radians(az)
        at = (1.7 * math.cos(a), 1.7 * math.sin(a), HOLE_R)
        k.cut(band, k.cyl(f"hole_cut{i}", HOLE_R, 3.4, at=at, rot=(0, 90, az), verts=16))

    # Cap at the apex: a small drum and a ball, top at z 2.2.
    k.cyl("cap_drum", 0.14, 0.12, at=(0, 0, 2.0), mat=orange, verts=12, bevel=0.01)
    k.sphere("cap_ball", 0.12, at=(0, 0, 2.08), mat=cream, segments=12)

    # Climbing holds: squashed balls pressed into the surface, away from the holes.
    holds = [(0, 1.6), (45, 1.6), (135, 1.6), (180, 1.6), (270, 1.6), (315, 1.6),
             (10, 1.15), (150, 1.15), (260, 1.15), (285, 1.15),
             (0, 0.7), (45, 0.7), (160, 0.7), (250, 0.7),
             (60, 1.85), (240, 1.85)]
    for i, (az, z) in enumerate(holds):
        a = math.radians(az)
        r_xy = R * math.sqrt(max(0.0, 1 - (z / TOP) ** 2))
        p = (r_xy * math.cos(a) * 0.985, r_xy * math.sin(a) * 0.985, z * 0.985)
        r = (0.12, 0.10, 0.14)[i % 3]
        k.sphere(f"hold{i}", r, at=p, scale=(1, 1, 0.6), segments=8,
                 mat=lime if i % 2 == 0 else red)
