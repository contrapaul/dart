"""Round sludge pool: a ring of plum rock banks around a glowing lime
pool, 8 m across and 1 m high, with 2.4 m openings in the +Y and -Y
sides to join Sludge river pieces. Foam bubbles on the surface."""

import math


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    bed = k.mat("bed", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    sludge = k.mat("sludge", k.SLUDGE, "glow", glow=2)
    rail = k.mat("rail", k.PL_METAL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.PL_METAL_L, "metal")
    foam = k.mat("foam", k.SLUDGE_MINT, "glow", glow=1.5)
    trim = k.mat("trim", k.PURPLE, "painted", wear=0.3)

    # Ring bank: inner face at radius 3.2 m rising to the outer rim at 4 m.
    profile = [(3.2, 0.0), (3.2, 0.45), (3.6, 0.85), (4.0, 1.0),
               (4.0, 0.0), (3.2, 0.0)]
    ring = k.lathe("ring", profile, mat=rock, verts=48)
    k.cyl("bed", 3.3, 0.3, at=(0, 0, 0.15), mat=bed, verts=36)
    rail_ring = k.torus("rail", 3.3, 0.08, at=(0, 0, 0.96), mat=rail)
    # Openings 2.4 m wide in the +Y and -Y sides, for the river pieces.
    for s in (-1, 1):
        cutter = k.box(f"cut{s}", (2.4, 1.3, 1.1), at=(0, s * 3.35, 0.5))
        k.cut(ring, cutter)
        k.cut(rail_ring, k.box(f"cutrail{s}", (2.4, 1.3, 0.3), at=(0, s * 3.35, 0.96)))
    trim_ring = k.torus("purple_trim", 3.95, 0.05, at=(0, 0, 0.55), mat=trim)
    for s in (-1, 1):
        k.cut(trim_ring, k.box(f"cuttrim{s}", (2.4, 1.3, 0.3), at=(0, s * 3.95, 0.55)))
    for i in range(12):
        a = math.pi * 2 * i / 12
        if abs(math.sin(a)) > 0.85 and abs(math.cos(a)) < 0.5:
            continue
        k.cyl(f"bolt{i}", 0.05, 0.05, at=(3.68 * math.cos(a), 3.68 * math.sin(a), 1.02),
              mat=bolt, verts=8)
    # Rock lumps on the inner slope, so the wall is not a flat ring.
    for i in range(8):
        a = math.pi * 2 * i / 8 + math.pi / 8
        k.rock(f"lump{i}", (0.55, 0.55, 0.45), at=(3.25 * math.cos(a), 3.25 * math.sin(a), 0.58),
               rot=(0, 0, math.degrees(a)), mat=rock, seed=20 + i, rough=0.25, detail=1)
    # Sludge 0.6 m below the rim, with foam bubbles on it.
    k.cyl("sludge", 3.2, 0.12, at=(0, 0, 0.4), mat=sludge, verts=40)
    for i, (x, y, r) in enumerate(((-1.6, -1.0, 0.22), (1.2, 1.4, 0.26),
                                   (-0.4, 2.0, 0.16), (2.2, -1.6, 0.14),
                                   (-2.2, 0.8, 0.18), (0.6, -2.2, 0.2))):
        k.sphere(f"bubble{i}", r, at=(x, y, 0.44), mat=foam, segments=10,
                 scale=(1, 1, 0.6))
