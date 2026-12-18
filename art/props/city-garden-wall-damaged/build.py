"""Garden wall, damaged: a big V-shaped gap smashed through the left part of
the wall down to knee height, the hedge behind torn and one clump fallen on
its side in front, broken blocks and cap chunks lying in front of the gap,
and purple foam sitting in the gap with a blob stuck to the right face."""


def build(k):
    p = k.base("city-garden-wall")
    foam = k.mat("foam", k.PURPLE, "foam")

    # 1. The V gap: two jagged rock cutters, wide at the top (x -1.6 to 0.0)
    # narrowing towards the bottom, so the wall is broken down to about 0.4 m.
    # The cutters reach through the wall in y and into the hedge behind it.
    # The plinth stays. Cut the body, trim, band, cap and hedge.
    def vcut(ob):
        k.cut(ob, k.rock("vc_top", (1.5, 1.3, 1.3), at=(-0.8, -0.2, 1.35),
                         seed=21, rough=0.2, detail=2, flat_bottom=False))
        k.cut(ob, k.rock("vc_low", (0.85, 1.3, 1.0), at=(-0.8, -0.2, 0.7),
                         seed=22, rough=0.2, detail=2, flat_bottom=False))

    for name in ("body", "trim", "band", "cap", "hedge"):
        vcut(p[name])

    # The breeze band bars inside the gap are gone with it, and the blast
    # took the hedge clumps over the gap and the torn edge with it (they
    # were heavy; the budget needs them gone).
    for i in range(4):
        k.drop(p[f"barh{i}"])
        k.drop(p[f"barv{i}"])
    for i in range(4):
        k.drop(p[f"clump{i}"])

    # 2. One hedge clump knocked over, lying on its side in front of the gap.
    k.sphere("clump_fallen", 0.3, at=(-0.9, 0.22, 0.25), rot=(90, 0, 20),
             mat="leaf", segments=8, scale=(1.4, 0.8, 0.7))

    # 3. Broken blocks and two cap chunks lying in front of the gap, inside
    # the catalogue depth (y up to about +0.45).
    k.rubble("blocks", (1.3, 0.4, 0.4), at=(-0.85, 0.2, 0), mat="block", seed=5, count=4)
    k.box("capchunk1", (0.55, 0.3, 0.13), at=(-1.3, 0.2, 0.13), rot=(10, -6, 25),
          mat="cream", bevel=0.02, segments=1)
    k.box("capchunk2", (0.45, 0.28, 0.12), at=(-0.35, 0.22, 0.12), rot=(-14, 8, -18),
          mat="cream", bevel=0.02, segments=1)

    # 4. Foam: a growth sitting in the gap, and a blob stuck to the face of
    # the right part of the wall.
    k.foam_growth("gapfoam", (1.4, 1.0, 1.0), at=(-0.85, -0.05, 0.42), mat=foam, seed=3, count=6)
    k.foam_growth("blob", (1.0, 0.5, 0.9), at=(0.9, 0.22, 0.5), mat=foam, seed=8, count=4)
