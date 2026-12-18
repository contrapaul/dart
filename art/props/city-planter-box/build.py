"""City planter box: a long brick planter on a concrete plinth, cream cap with a
teal trim band, soil inside, leafy mounds with clusters of orange, lilac and
cream flowers."""

import math


def build(k):
    brick = k.mat("brick", k.ROOF_TERRA, "brick", colour2=k.CONCRETE_L, axis="X")
    stone = k.mat("stone", k.CONCRETE, "concrete")
    cream = k.mat("cream", k.CREAM, "plastic")
    teal = k.mat("teal", k.TEAL, "painted")
    soil = k.mat("soil", k.DIRT, "dirt", colour2=k.DIRT_D)
    leaf = k.mat("leaf", k.GRASS, "plastic")
    leaf_d = k.mat("leaf_dark", k.GRASS_D, "plastic")
    f_orange = k.mat("f_orange", k.ORANGE, "plastic")
    f_lilac = k.mat("f_lilac", k.WALL_LILAC, "plastic")
    f_cream = k.mat("f_cream", k.CREAM, "plastic")

    # Plinth and brick body.
    k.box("plinth", (2.0, 0.8, 0.10), at=(0, 0, 0.05), mat=stone, bevel=0.02)
    k.box("body", (1.86, 0.66, 0.52), at=(0, 0, 0.36), mat=brick, bevel=0.02)
    # Four cream corner piers.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"pier{sx}{sy}", (0.16, 0.16, 0.52), at=(sx * 0.85, sy * 0.25, 0.36),
                  mat=cream, bevel=0.02)
    # Teal band under the cap, then the cream cap slab.
    k.box("band", (1.94, 0.74, 0.05), at=(0, 0, 0.645), mat=teal, bevel=0.01)
    k.box("cap", (2.0, 0.8, 0.12), at=(0, 0, 0.68), mat=cream, bevel=0.03)
    # Thin cream band at mid-height of the brick body (replaces the teal squares).
    k.box("waist", (1.90, 0.70, 0.08), at=(0, 0, 0.36), mat=cream, bevel=0.01)
    # Soil inside the cap, covered by the leafy mounds.
    k.box("soil", (1.7, 0.55, 0.10), at=(0, 0, 0.74), mat=soil, bevel=0.03)

    # Leafy mounds: overlapping squashed green balls along the box, tops about
    # 0.35 m over the cap (cap top z 0.74).
    mounds = [(-0.68, 0.04, 0.32), (-0.42, -0.07, 0.28), (-0.12, 0.05, 0.35),
              (0.18, -0.06, 0.30), (0.46, 0.06, 0.33), (0.72, -0.03, 0.28)]
    for i, (x, y, r) in enumerate(mounds):
        k.sphere(f"mound{i}", r, at=(x, y, 0.84), scale=(1, 1, 0.7),
                 mat=leaf if i % 2 else leaf_d, segments=8)

    # Flower clusters on and between the mounds: 3 to 4 balls of one colour.
    clusters = [(-0.68, 0.04, 1.00, f_orange), (-0.42, -0.07, 0.96, f_cream),
                (-0.12, 0.05, 1.02, f_lilac), (0.18, -0.06, 0.98, f_orange),
                (0.46, 0.06, 1.00, f_lilac), (0.72, -0.03, 0.96, f_cream),
                (-0.27, 0.02, 0.92, f_orange), (0.33, 0.03, 0.93, f_cream),
                (0.04, -0.02, 0.94, f_lilac)]
    counts = [3, 4, 3, 3, 4, 3, 3, 3, 3]
    for ci, (cx, cy, cz, fm) in enumerate(clusters):
        for j in range(counts[ci]):
            a = 2.4 * j + ci
            rr = 0.09 if j == 0 else 0.065
            dz = 0.0 if j == 0 else 0.04
            k.sphere(f"fl{ci}_{j}", rr, at=(cx + 0.07 * math.cos(a),
                      cy + 0.07 * math.sin(a), cz + dz), mat=fm, segments=6)