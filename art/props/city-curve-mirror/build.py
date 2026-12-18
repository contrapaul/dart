"""Corner mirror: an orange pole on a concrete foot, with a big round convex
mirror in an orange rim, tilted a little down, facing +Y."""
import math


def build(k):
    base = k.mat("base", k.CONCRETE, "concrete")
    orange = k.mat("orange", k.ORANGE, "painted")
    teal = k.mat("teal", k.TEAL_D, "painted")
    glass = k.mat("glass", k.GLASS, "plastic", rough=0.15)

    # Concrete foot and round plinth, bottom at z 0.
    k.box("foot", (0.36, 0.36, 0.12), at=(0, 0, 0.06), mat=base, bevel=0.03)
    k.cyl("plinth", 0.16, 0.16, at=(0, 0, 0.20), mat=base, verts=12, bevel=0.02)

    # Orange pole, slightly tapered, with two teal collars.
    k.cyl("pole", 0.075, 2.35, at=(0, 0, 1.45), mat=orange, r2=0.06, verts=12, bevel=0.01)
    k.cyl("collar_low", 0.095, 0.06, at=(0, 0, 0.42), mat=teal, verts=12)
    k.cyl("collar_high", 0.09, 0.06, at=(0, 0, 2.30), mat=teal, verts=12)

    # Bracket from the pole top up to the mirror back.
    k.box("bracket", (0.12, 0.22, 0.40), at=(0, 0, 2.66), mat=orange, bevel=0.015)

    # Mirror head, tilted 10 degrees down (normal points +Y and a little -Z).
    tilt = math.radians(10)
    n = (0.0, math.cos(tilt), -math.sin(tilt))   # mirror normal
    v = (0.0, n[2], -n[1])                       # ring basis vector
    C = (0.0, 0.08, 2.76)                        # mirror centre
    k.torus("rim", 0.40, 0.05, at=C, rot=(-100, 0, 0), mat=orange, major=20, minor=8)
    k.sphere("glass", 0.38, at=C, rot=(-10, 0, 0), mat=glass, scale=(1, 0.35, 1), segments=10)
    k.cyl("back", 0.34, 0.05, at=(C[0], C[1] - 0.13 * n[1], C[2] - 0.13 * n[2]),
          rot=(-100, 0, 0), mat=teal, verts=12, bevel=0.01)
    # Four small teal bolts on the rim face.
    for i, a in enumerate((45, 135, 225, 315)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        p = (C[0] + 0.40 * ca,
             C[1] + 0.40 * sa * v[1] + 0.045 * n[1],
             C[2] + 0.40 * sa * v[2] + 0.045 * n[2])
        k.sphere(f"bolt{i}", 0.025, at=p, mat=teal, segments=6)
