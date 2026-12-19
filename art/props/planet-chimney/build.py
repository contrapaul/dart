"""Chimney stack: a tall tapered round stack on a square riveted base.

12 m high, 2 m across at the foot, glowing mint rings every 3 m, a
ladder up the front (+Y), and pale foam puffs rising from the top.
"""


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    purple = k.mat("purple", k.PURPLE_D, "painted", wear=0.3)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    rivet = k.mat("rivet", k.PL_METAL_L, "metal")
    mint = k.mat("mint", k.SLUDGE_MINT, "glow", glow=2.5)
    foam = k.mat("foam", "#d8fff4", "foam")

    # Square base: rock foot, hazard stripe band, riveted top slab.
    k.box("foot", (3.0, 3.0, 0.5), at=(0, 0, 0.25), mat=rock, bevel=0.06)
    k.box("stripe", (3.0, 2.9, 0.3), at=(0, 0, 0.65), mat=stripe, bevel=0.02)
    k.box("slab", (3.0, 3.0, 0.35), at=(0, 0, 0.95), mat=dark, bevel=0.04)
    for x in (-1.2, -0.6, 0.0, 0.6, 1.2):
        for s in (-1, 1):
            k.cyl(f"rivet_x{x}_{s}", 0.05, 0.06, at=(x, s * 1.48, 0.95), rot=(90, 0, 0), mat=rivet, verts=8)
            k.cyl(f"rivet_y{x}_{s}", 0.05, 0.06, at=(s * 1.48, x, 0.95), rot=(0, 90, 0), mat=rivet, verts=8)

    # Tapered stack, 1.0 m radius at the foot to 0.88 m at the top.
    k.cyl("stack", 1.0, 10.3, at=(0, 0, 6.25), mat=panel, r2=0.88, verts=24, bevel=0.03)
    # Purple bands at the foot and near the top.
    k.torus("band_base", 1.02, 0.07, at=(0, 0, 1.45), mat=purple)
    k.torus("band_top", 0.9, 0.07, at=(0, 0, 10.9), mat=purple)
    # Glowing mint rings every 3 m.
    for z, r in ((3.0, 0.976), (6.0, 0.952), (9.0, 0.928)):
        k.torus(f"ring{z}", r + 0.015, 0.055, at=(0, 0, z), mat=mint)
    # Rivets in rows of three around the stack.
    for z, r in ((2.0, 1.0), (5.0, 0.96), (8.0, 0.93)):
        for a in (30, 150, 270):
            import math
            k.cyl(f"stud{z}_{a}", 0.05, 0.06, at=(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z), rot=(0, 0, 0), mat=rivet, verts=8)

    # Ladder on the front (+Y), rails and rungs every 0.4 m.
    for sx in (-0.28, 0.28):
        k.box(f"rail{sx}", (0.09, 0.06, 9.6), at=(sx, 1.06, 6.0), mat=rivet, bevel=0.02)
    for i in range(23):
        k.cyl(f"rung{i}", 0.035, 0.62, at=(0, 1.06, 1.35 + i * 0.4), rot=(0, 90, 0), mat=rivet, verts=10)

    # Rim and dark mouth at the top.
    k.torus("rim", 0.88, 0.09, at=(0, 0, 11.4), mat=purple)
    k.cyl("mouth", 0.8, 0.25, at=(0, 0, 11.35), mat=dark, verts=24)

    # Steam puffs rising clear of the top: wide and flat, growing and
    # drifting as they rise, with air between them (Claude's review).
    for i, (r, x, z) in enumerate(((0.45, 0.0, 11.95), (0.6, 0.25, 12.6), (0.75, 0.55, 13.35))):
        k.sphere(f"puff{i}", r, at=(x, 0.0, z), mat=foam, segments=12, scale=(1.4, 1.2, 0.45))
