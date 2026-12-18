"""Fallen log: a tapered trunk lying along X, bark sides, light cut ends with
rings, one stubby branch toward +Y, bark ridges on top, a moss cap.

Body ~3.3 m long, radius 0.33 at -X tapering to 0.28 at +X. Centre at z 0.33
so the bottom rests on z 0. Catalogue size 3.5 x 0.8 x 0.7 m.
"""


def build(k):
    bark = k.mat("bark", k.WOOD_D, "wood", colour2=k.DIRT_D, bump=1.2, scale=0.8, axis="X")
    cut = k.mat("cut", k.WOOD, "wood", colour2=k.CREAM, bump=0.6, scale=1.0, axis="X")
    ring = k.mat("ring", k.WOOD_D, "wood", colour2=k.WOOD, bump=0.4, scale=1.0)
    moss = k.mat("moss", k.GRASS_D, "rock", colour2=k.GRASS, bump=1.0, scale=0.6)

    # Trunk body: a frustum lying along X (r at -X end, r2 at +X end).
    k.cyl("body", 0.33, 3.3, at=(0, 0, 0.33), rot=(0, 90, 0), r2=0.28,
          mat=bark, verts=24, bevel=0.02)

    # Cut ends: light wood discs just proud of the bark, each with two rings.
    k.cyl("end_a", 0.315, 0.03, at=(-1.655, 0, 0.33), rot=(0, 90, 0), mat=cut, verts=24)
    k.cyl("end_b", 0.265, 0.03, at=(1.655, 0, 0.33), rot=(0, 90, 0), mat=cut, verts=24)
    k.torus("ring_a1", 0.21, 0.014, at=(-1.675, 0, 0.33), rot=(0, 90, 0), mat=ring, major=24)
    k.torus("ring_a2", 0.11, 0.012, at=(-1.675, 0, 0.33), rot=(0, 90, 0), mat=ring, major=24)
    k.torus("ring_b1", 0.17, 0.013, at=(1.675, 0, 0.33), rot=(0, 90, 0), mat=ring, major=24)
    k.torus("ring_b2", 0.09, 0.011, at=(1.675, 0, 0.33), rot=(0, 90, 0), mat=ring, major=24)

    # Stubby branch: a short tapered stub angled up and out toward +Y (the front),
    # with a light cut face on its tip.
    k.cyl("branch", 0.09, 0.32, at=(0.5, 0.35, 0.55), rot=(-70, 0, 0), r2=0.07,
          mat=bark, verts=16, bevel=0.015)
    k.cyl("branch_cut", 0.065, 0.025, at=(0.5, 0.50, 0.62), rot=(-70, 0, 0),
          mat=cut, verts=16)

    # Bark ridges: chunky strips lying along the trunk, one on top, one on the
    # front side, so the sides do not read blank.
    k.box("ridge_top", (1.0, 0.09, 0.08), at=(-0.7, 0, 0.62), mat=bark, bevel=0.02)
    k.box("ridge_side", (0.9, 0.08, 0.08), at=(0.7, 0.23, 0.51), mat=bark, bevel=0.02)

    # Moss cap: a squashed moss-green rock sunk into the top toward -X,
    # echoing the rock family's moss caps.
    k.rock("moss_cap", (0.45, 0.35, 0.2), at=(-0.1, -0.05, 0.58), mat=moss,
            seed=5, rough=0.25, flat_bottom=False)
