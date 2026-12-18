"""Street tree: a round canopy of two-green clumps on a straight trunk, in a
square iron grate set in the pavement."""


def build(k):
    iron = k.mat("iron", k.CHARCOAL, "painted", wear=0.3)
    dirt = k.mat("dirt", k.DIRT, "dirt", colour2=k.DIRT_D)
    bark = k.mat("bark", k.WOOD_D, "wood", colour2=k.WOOD)
    leaf = k.mat("leaf", k.GRASS, "plastic", wear=0.2)
    leaf_d = k.mat("leaf_d", k.GRASS_D, "plastic", wear=0.2)

    # Square iron grate, 1.5 m across, top at z 0.12: a frame plus grid bars.
    G = 1.5
    for s in (-1, 1):
        k.box(f"frame_x{s}", (G, 0.08, 0.12), at=(0, s * (G / 2 - 0.04), 0.06), mat=iron, bevel=0.01)
        k.box(f"frame_y{s}", (0.08, G, 0.12), at=(s * (G / 2 - 0.04), 0, 0.06), mat=iron, bevel=0.01)
    for i in range(-2, 3):
        k.box(f"bar_x{i}", (G - 0.16, 0.05, 0.08), at=(0, i * 0.24, 0.06), mat=iron)
        k.box(f"bar_y{i}", (0.05, G - 0.16, 0.08), at=(i * 0.24, 0, 0.06), mat=iron)
    # Soil in the pit, filling the grate opening down to z 0.
    k.cyl("soil", 0.62, 0.10, at=(0, 0, 0.05), mat=dirt, verts=16)

    # Trunk: straight, flaring slightly at the base, z 0.1 up to z 3.3.
    k.lathe("trunk", [(0.0, 0.0), (0.24, 0.0), (0.20, 0.35), (0.165, 1.4),
                      (0.15, 2.6), (0.14, 3.2), (0.0, 3.2)],
            at=(0, 0, 0.1), mat=bark, verts=14)
    # Two stub branches reaching into the canopy.
    k.pipe("branch_l", [(0, 0.0, 2.5), (-0.45, 0.2, 3.3)], 0.07, mat=bark, verts=10)
    k.pipe("branch_r", [(0, 0.0, 2.7), (0.42, -0.18, 3.5)], 0.07, mat=bark, verts=10)

    # Canopy: merged rounded clumps, top at z 6.0, radius within 1.5 m.
    k.sphere("crown", 1.35, at=(0, 0, 4.35), mat=leaf, segments=16)
    k.sphere("clump_top", 0.70, at=(0.15, -0.1, 5.30), mat=leaf_d, segments=16)
    k.sphere("clump_l", 0.85, at=(-0.65, 0.25, 4.55), mat=leaf_d, segments=16)
    k.sphere("clump_r", 0.80, at=(0.70, -0.2, 4.45), mat=leaf, segments=16)
    k.sphere("clump_front", 0.65, at=(0.1, 0.85, 4.0), mat=leaf, segments=16)
    k.sphere("clump_back", 0.65, at=(-0.2, -0.85, 4.1), mat=leaf_d, segments=16)
