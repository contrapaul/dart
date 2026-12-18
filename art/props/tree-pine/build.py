"""Pine tree: 0.5 m of visible brown trunk under three stacked green tiers
that get smaller upward, each tier with a soft rounded lip at its base and
a rounded tip, like a soft toy.

Catalogue size 2.4 x 2.4 x 5.5 m. Trunk z 0 to 0.9, radius 0.18, wood kind
along Z; the lowest tier starts at z 0.5 so half a metre of trunk shows.
Tiers: bottom z 0.5 to 2.76 (base radius 1.15, k.GRASS_D), middle z 2.15 to
4.1 (base radius 0.9, #64a83c), top z 3.6 to 5.5 (base radius 0.68, k.GRASS).
Rock kind with two shades for the greens, wood grain for the bark.
"""


def build(k):
    bark = k.mat("bark", k.WOOD, "wood", colour2=k.WOOD_D, bump=1.1, scale=0.8, axis="Z")
    pine_bot = k.mat("pine_bot", k.GRASS_D, "rock", colour2="#3f7323", bump=1.2, scale=0.6)
    pine_mid = k.mat("pine_mid", "#64a83c", "rock", colour2=k.GRASS_D, bump=1.2, scale=0.6)
    pine_top = k.mat("pine_top", k.GRASS, "rock", colour2="#64a83c", bump=1.2, scale=0.6)
    ground = k.mat("ground", k.GRASS, "grass", colour2=k.GRASS_D, bump=1.0, scale=0.8)
    # Ground patch under the trunk, so the foot reads as planted.
    k.cyl("ground_patch", 0.62, 0.1, at=(0, 0, 0.05), mat=ground, verts=24, bevel=0.02)
    # Trunk: straight 0.18 m radius column of wood, 0.5 m visible below the
    # lowest tier, the rest buried inside it.
    k.lathe("trunk", [
        (0.0, 0.0), (0.24, 0.0), (0.22, 0.08), (0.18, 0.3),
        (0.18, 0.85), (0.0, 0.9),
    ], at=(0, 0, 0), mat=bark, verts=16)
    # Root bumps around the foot, sunk low so the trunk stays visible.
    k.rock("root1", (0.5, 0.44, 0.24), at=(0.3, 0.14, 0.11), mat=bark, seed=5, rough=0.3)
    k.rock("root2", (0.46, 0.42, 0.22), at=(-0.26, 0.22, 0.10), mat=bark, seed=11, rough=0.3)
    k.rock("root3", (0.44, 0.4, 0.2), at=(-0.1, -0.3, 0.10), mat=bark, seed=17, rough=0.3)
    k.rock("root4", (0.42, 0.38, 0.18), at=(0.22, -0.26, 0.09), mat=bark, seed=23, rough=0.3)
    # Bottom tier: base radius 1.15, rounded lip (0.08 m) at the base rim,
    # sides curve in to a rounded tip.
    k.lathe("cone_bottom", [
        (0.0, 0.5), (1.07, 0.5), (1.13, 0.52), (1.15, 0.58),
        (1.05, 0.95), (0.88, 1.4), (0.70, 1.85), (0.52, 2.25),
        (0.34, 2.55), (0.18, 2.70), (0.08, 2.74), (0.0, 2.76),
    ], at=(0, 0, 0), mat=pine_bot, verts=24)
    # Middle tier: base radius 0.9, rounded lip, overlapping the bottom tip.
    k.lathe("cone_mid", [
        (0.0, 2.15), (0.82, 2.15), (0.88, 2.17), (0.90, 2.23),
        (0.82, 2.55), (0.68, 2.95), (0.52, 3.35), (0.36, 3.7),
        (0.22, 3.95), (0.10, 4.06), (0.0, 4.1),
    ], at=(0, 0, 0), mat=pine_mid, verts=24)
    # Top tier: base radius 0.68, rounded lip, tapering to a rounded dome
    # tip at z 5.5.
    k.lathe("cone_top", [
        (0.0, 3.6), (0.60, 3.6), (0.66, 3.62), (0.68, 3.68),
        (0.60, 4.0), (0.50, 4.35), (0.39, 4.7), (0.28, 5.0),
        (0.18, 5.25), (0.10, 5.40), (0.04, 5.47), (0.0, 5.5),
    ], at=(0, 0, 0), mat=pine_top, verts=24)
