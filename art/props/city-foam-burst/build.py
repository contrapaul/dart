"""Foam burst: a pastel wall section cracked open with purple foam bursting
through to the front, lime tips, and foam spilling to the ground."""


def build(k):
    wall = k.mat("wall", k.WALL_MINT, "plastic", wear=0.3)
    trim = k.mat("trim", k.CREAM, "plastic", wear=0.2)
    base = k.mat("base", k.CONCRETE, "concrete")
    foam = k.mat("foam", k.PURPLE, "foam")
    foam_lime = k.mat("foam_lime", k.LIME, "foam")

    # Wall section: 3.8 wide, 0.4 thick, 3.3 high, plus a cream cap to 3.5.
    wall_part = k.box("wall", (3.8, 0.4, 3.3), at=(0, 0, 1.65), mat=wall, bevel=0.03)
    k.box("cap", (4.0, 0.6, 0.2), at=(0, 0, 3.4), mat=trim, bevel=0.03)
    k.box("footing", (4.0, 0.7, 0.3), at=(0, 0, 0.15), mat=base, bevel=0.03)
    # Cream pilasters frame the ends.
    for s in (-1, 1):
        k.box(f"pilaster{s}", (0.35, 0.55, 3.0), at=(s * 1.75, 0, 1.65), mat=trim, bevel=0.03)

    # The burst: crack the wall open in the middle with a rock cutter.
    k.cut(wall_part, k.rock("burst_cut", (2.4, 1.2, 2.0), at=(0, 0, 1.7), seed=4, rough=0.45, detail=2))

    # Main foam mass bulging out of the hole to the front.
    k.foam_growth("burst", (2.6, 1.6, 2.4), at=(0, 0.8, 1.1), mat=foam, seed=3, count=10)
    # Second growth spilling down the front of the wall to the ground.
    k.foam_growth("spill", (1.6, 1.0, 1.8), at=(-0.4, 0.6, 0.0), mat=foam, seed=21, count=6)
    # Foam spread on the ground in front.
    k.foam_growth("pool", (3.2, 1.4, 0.5), at=(0, 1.3, 0.0), mat=foam, seed=9, count=7)
    # Lime accent on top of the main mass.
    k.foam_growth("tips", (1.0, 0.8, 0.8), at=(0.3, 1.1, 2.3), mat=foam_lime, seed=31, count=3)
    # Rubble of broken wall below the hole.
    k.rubble("rubble", (2.4, 1.0, 0.6), at=(0, 0.7, 0.3), mat="base", seed=2, count=5)
    # A chunk of wall knocked loose, leaning on the rubble.
    k.box("chunk", (0.7, 0.16, 0.5), at=(-1.15, 0.85, 0.55), rot=(15, 0, 25), mat=wall, bevel=0.02)
    k.box("chunk2", (0.5, 0.14, 0.4), at=(1.05, 0.95, 0.5), rot=(10, 0, -30), mat=wall, bevel=0.02)
