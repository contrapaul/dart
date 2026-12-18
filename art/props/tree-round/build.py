"""Round tree: a straight brown trunk with three root bumps, and a chunky lumpy
crown of five overlapping green blobs (rock-medium family: rock kind, two shades).

Catalogue size 2.6 x 2.6 x 4.5 m. Trunk z 0 to ~3.05 (top buried in the crown), crown fills z ~2.7 to 4.5.
"""


def build(k):
    bark = k.mat("bark", k.WOOD, "wood", colour2=k.WOOD_D, bump=1.1, scale=0.8, axis="Z")
    leaf = k.mat("leaf", k.GRASS, "rock", colour2=k.GRASS_D, bump=1.2, scale=0.6)
    # Trunk: chunky lathe with a flared foot, z 0 to 3.05 (top buried in the crown).
    k.lathe("trunk", [
        (0.0, 0.0), (0.34, 0.0), (0.30, 0.08), (0.22, 0.35),
        (0.18, 1.2), (0.17, 2.4), (0.19, 2.9), (0.0, 3.05),
    ], at=(0, 0, 0), mat=bark, verts=16)
    # Root bumps around the foot, three lumps at 120 degrees apart.
    k.rock("root1", (0.55, 0.5, 0.34), at=(0.32, 0.12, 0.14), mat=bark, seed=5, rough=0.3)
    k.rock("root2", (0.5, 0.46, 0.3), at=(-0.28, 0.2, 0.12), mat=bark, seed=11, rough=0.3)
    k.rock("root3", (0.48, 0.44, 0.28), at=(-0.05, -0.34, 0.11), mat=bark, seed=17, rough=0.3)
    # Crown: five overlapping blobs, main one biggest, top of the tree at ~4.5.
    k.rock("crown_main", (2.4, 2.3, 1.85), at=(0, 0, 3.6), mat=leaf, seed=3, rough=0.3, detail=2)
    k.rock("crown_front", (1.3, 1.25, 1.2), at=(0.2, 0.66, 3.1), mat=leaf, seed=8, rough=0.3, detail=2)
    k.rock("crown_back", (1.25, 1.2, 1.15), at=(-0.3, -0.68, 3.15), mat=leaf, seed=21, rough=0.3, detail=2)
    k.rock("crown_left", (1.1, 1.05, 1.05), at=(-0.78, 0.12, 3.4), mat=leaf, seed=13, rough=0.3, detail=2)
    k.rock("crown_right", (1.0, 0.95, 0.95), at=(0.72, -0.18, 3.4), mat=leaf, seed=31, rough=0.3, detail=2)