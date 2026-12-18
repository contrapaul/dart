"""Chimney stack: a tall round concrete stack that tapers, orange and cream
bands near the top, a steel rim, and a ladder with brackets on the front (+Y)."""


def build(k):
    concrete = k.mat("stack", k.CONCRETE, "concrete", wear=0.15)
    orange = k.mat("band", k.ORANGE, "plastic")
    cream = k.mat("band_cream", k.CREAM, "plastic")
    steel = k.mat("steel", k.STEEL_D, "metal")

    # Plinth and flange.
    k.box("plinth", (1.6, 1.6, 0.5), at=(0, 0, 0.25), mat=concrete, bevel=0.03)
    k.box("door", (0.55, 0.05, 0.36), at=(0, 0.795, 0.24), mat=steel, bevel=0.01)
    k.cyl("flange", 0.72, 0.16, at=(0, 0, 0.56), mat=steel, verts=24, bevel=0.015)

    # The stack: a frustum, wide at the bottom, a little narrower at the top.
    k.cyl("stack", 0.62, 7.3, at=(0, 0, 4.05), mat=concrete, r2=0.45, verts=24)

    # Stiffener rings partway up, so the tall shaft is not blank.
    for i, z in enumerate((2.0, 3.8, 5.6)):
        r = 0.62 - (z - 0.4) * 0.17 / 7.3 + 0.025
        k.cyl(f"seam{i}", r, 0.14, at=(0, 0, z), mat=steel, verts=24, bevel=0.01)

    # Orange and cream bands near the top.
    k.cyl("band_orange", 0.52, 0.40, at=(0, 0, 6.55), mat=orange, verts=24, bevel=0.02)
    k.cyl("band_cream", 0.51, 0.35, at=(0, 0, 7.10), mat=cream, verts=24, bevel=0.02)

    # Top rim: a hollow tube with a dark disc sunk inside it.
    k.tube("rim", 0.52, 0.36, 0.30, at=(0, 0, 7.85), mat=steel)
    k.cyl("throat", 0.37, 0.06, at=(0, 0, 7.74), mat=steel, verts=24)

    # Ladder on the front (+Y): two rails, rungs, and brackets to the stack.
    for s in (-1, 1):
        k.box(f"rail{s}", (0.09, 0.09, 6.95), at=(s * 0.20, 0.70, 3.975), mat=steel, bevel=0.015)
    z = 0.95
    i = 0
    while z <= 7.16:
        k.cyl(f"rung{i}", 0.035, 0.40, at=(0, 0.70, z), rot=(0, 90, 0), mat=steel, verts=12)
        z += 0.45
        i += 1
    for bz in (1.2, 3.0, 4.8, 6.6):
        for s in (-1, 1):
            k.box(f"bracket{s}{bz:.1f}", (0.07, 0.30, 0.07), at=(s * 0.20, 0.56, bz), mat=steel, bevel=0.01)
