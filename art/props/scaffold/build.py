"""Scaffold: a toy scaffold tower. Steel tubes and couplers, two plank decks
at 1.8 m and 3.6 m, cross braces on every face."""

import math


def build(k):
    SX, SY = 1.37, 0.62        # standard (upright) positions
    H = 3.95                   # standard height, caps bring it to 4.0
    levels = (0.15, 1.695, 2.70, 3.495, 3.90)   # ledger heights

    tube = k.mat("tube", k.STEEL, "painted", wear=0.3)
    dark = k.mat("coupler", k.STEEL_D, "painted")
    wood = k.mat("plank", k.WOOD, "wood")
    orange = k.mat("trim", k.ORANGE, "plastic", wear=0.4)

    # Standards with base plates and orange caps.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"std{sx}{sy}", 0.055, H, at=(sx * SX, sy * SY, H / 2), mat=tube, verts=12)
            k.box(f"plate{sx}{sy}", (0.26, 0.26, 0.05), at=(sx * SX, sy * SY, 0.025), mat=dark, bevel=0.01)
            k.box(f"cap{sx}{sy}", (0.16, 0.16, 0.05), at=(sx * SX, sy * SY, H + 0.025), mat=orange, bevel=0.01)

    # Ledgers: two along X (front and back) and two along Y (sides) at each level.
    for z in levels:
        for sy in (-1, 1):
            k.cyl(f"lx{sy}_{z:.3f}", 0.045, 2.86, at=(0, sy * SY, z), rot=(0, 90, 0), mat=tube, verts=12)
        for sx in (-1, 1):
            k.cyl(f"ly{sx}_{z:.3f}", 0.045, 1.34, at=(sx * SX, 0, z), rot=(90, 0, 0), mat=tube, verts=12)

    # Plank decks. Tops sit at 1.80 and 3.60, planks rest on the ledgers.
    for deck, top in ((0, 1.80), (1, 3.60)):
        for i, y in enumerate((-0.46, -0.23, 0.0, 0.23, 0.46)):
            k.box(f"deck{deck}p{i}", (2.86, 0.20, 0.06), at=(0, y, top - 0.03), mat=wood, bevel=0.01)

    # Cross braces on the front and back faces, X pattern in both bays.
    Lf = math.hypot(2.74, 1.545)
    Af = math.degrees(math.atan2(2.74, 1.545))
    for sy in (-1, 1):
        for zm in (0.9225, 2.5975):
            for s in (-1, 1):
                k.cyl(f"brf{sy}{s}_{zm:.2f}", 0.03, Lf, at=(0, sy * SY, zm), rot=(0, s * Af, 0), mat=tube, verts=12)

    # Single diagonals on the side faces, one per bay.
    Ls = math.hypot(1.24, 1.545)
    As = math.degrees(math.atan2(1.24, 1.545))
    for sx in (-1, 1):
        for zm in (0.9225, 2.5975):
            k.cyl(f"brs{sx}_{zm:.2f}", 0.03, Ls, at=(sx * SX, 0, zm), rot=(-As, 0, 0), mat=tube, verts=12)

    # Couplers clamping the standards where the decks and top rail meet them.
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in (1.695, 3.495, 3.90):
                k.cyl(f"cp{sx}{sy}_{z:.3f}", 0.08, 0.10, at=(sx * SX, sy * SY, z), mat=dark, verts=12)

    # Orange toe boards along the plank edges of both decks.
    for top in (1.80, 3.60):
        for sy in (-1, 1):
            k.box(f"toe{top:.2f}{sy}", (2.86, 0.05, 0.14), at=(0, sy * 0.545, top + 0.07), mat=orange, bevel=0.01)
