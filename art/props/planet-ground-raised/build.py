"""Raised rock platform: a 4 x 4 x 1.5 m block of plum rock with a flat
walkable top, for the Planet ground group. Rocky sides (lumps set into a
smaller core, so the footprint stays 4 x 4 m and tiles), two darker strata
bands, lumps round the foot and one glowing lime crack down the front.
Written by Claude after two Glimmer rounds (PLANET-01).
"""
import math
import random

S, H = 4.0, 1.5


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    dark = k.mat("dark", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    top = k.mat("top", k.PL_ROCK_L, "rock", colour2=k.PL_ROCK)
    glow = k.mat("glow", k.SLUDGE, "glow", glow=2.5)
    rnd = random.Random(7)

    k.box("core", (3.7, 3.7, H - 0.15), at=(0, 0, (H - 0.15) / 2), mat=rock, bevel=0.08)
    k.box("top", (S, S, 0.15), at=(0, 0, H - 0.075), mat=top, bevel=0.04)

    # Each side: lumps reaching the 4 m edge, and two tilted strata pieces.
    for side in range(4):
        rz = side * 90
        for i, u in enumerate((-1.4, -0.45, 0.5, 1.35)):
            w = rnd.uniform(0.7, 1.1)
            h = rnd.uniform(0.35, 0.6)
            z = rnd.uniform(0.3, H - 0.25 - h / 2)
            x, y = _turn(u, 1.88, side)
            k.rock(f"lump{side}_{i}", (w, 0.3, h), at=(x, y, z), rot=(0, 0, rz), mat=rock,
                   seed=side * 10 + i + 1, rough=0.25, detail=1)
        for j, (u, z, tilt) in enumerate(((-1.0, 0.55, 3), (1.0, 0.5, -2), (-0.9, 1.05, -3), (1.0, 1.1, 2))):
            x, y = _turn(u, 1.86, side)
            k.box(f"strata{side}_{j}", (1.95, 0.1, 0.12), at=(x, y, z), rot=(0, 0, rz) if tilt == 0 else _tilt(rz, tilt),
                  mat=dark, bevel=0.03)
        for i in range(2):
            u = rnd.uniform(-1.5, 1.5)
            x, y = _turn(u, 1.75, side)
            k.rock(f"foot{side}_{i}", (0.5, 0.45, 0.3), at=(x, y, 0.12), rot=(0, 0, rnd.uniform(0, 360)),
                   mat=dark, seed=40 + side * 3 + i, rough=0.25, detail=1)

    # The lime crack: a zigzag down the front (+Y) face, joint to joint.
    pts = [(0.6, 1.3), (0.85, 1.0), (0.65, 0.7), (0.95, 0.4), (0.8, 0.1)]
    for i in range(len(pts) - 1):
        (x0, z0), (x1, z1) = pts[i], pts[i + 1]
        length = ((x1 - x0) ** 2 + (z1 - z0) ** 2) ** 0.5
        ang = math.degrees(math.atan2(x1 - x0, z1 - z0))
        k.box(f"crack{i}", (0.05, 0.06, length + 0.04), at=((x0 + x1) / 2, 1.99, (z0 + z1) / 2),
              rot=(0, ang, 0), mat=glow)


def _turn(u, d, side):
    """A point u along a side and d out from the centre, for side 0 (+Y),
    1 (-X), 2 (-Y), 3 (+X)."""
    return [(u, d), (-d, u), (-u, -d), (d, -u)][side]


def _tilt(rz, tilt):
    return (0, tilt, rz) if rz % 180 == 0 else (tilt, 0, rz)
