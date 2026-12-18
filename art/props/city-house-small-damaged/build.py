"""Town house, damaged: the reference for the City invasion group and every -damaged id.

Built on the approved city-house-small with k.base. The front left corner
is broken open at the upper floor and the roof above it is smashed in;
purple foam bulges out of the hole and has spilled down to the ground.
"""


def build(k):
    p = k.base("city-house-small")
    foam = k.mat("foam", k.PURPLE, "foam")
    foam_lime = k.mat("foam_lime", k.LIME, "foam")

    # Break the upper front left corner and the roof above it (rock cutters give a jagged edge).
    k.cut(p["walls"], k.rock("wall_break", (3.0, 2.6, 2.8), at=(-2.6, 2.6, 5.0), seed=4, rough=0.4, detail=2))
    k.cut(p["band"], k.rock("band_break", (2.0, 1.6, 1.0), at=(-2.8, 2.7, 3.3), seed=5, rough=0.4, detail=2))
    k.cut(p["fascia"], k.rock("fascia_break", (3.4, 2.8, 1.4), at=(-2.7, 2.7, 5.9), seed=6, detail=2))
    k.cut(p["roof"], k.rock("roof_break", (3.2, 2.8, 2.6), at=(-2.4, 2.2, 6.6), seed=7, rough=0.4, detail=2))
    gone = ("fw2_glass", "fw2_mull", "fw2_head", "fw2_jamb-1", "fw2_jamb1", "fw2_sill",
            "hip-11", "gutter_y1", "gutter_x-1", "pipe_fl")
    for name in list(p):
        if name.split(".")[0] in gone:  # a k.pipe's parts are name.0, name.1, name.j0
            k.drop(p[name])
    # The gutter torn loose, hanging from the right end.
    k.cyl("gutter_hang", 0.08, 5.0, at=(0.6, 3.36, 5.2), rot=(0, 72, 0), mat="trim", verts=12)
    # The balcony rail knocked down at its left end.
    k.drop(p["bal_rail"])
    k.box("bal_rail_bent", (2.7, 0.12, 0.1), at=(1.6, 3.96, 3.95), rot=(0, -8, 0), mat="trim", bevel=0.03)

    # Foam: a mass in the hole, a tongue down the front wall, a pool by the plinth.
    k.foam_growth("growth", (3.2, 2.4, 3.0), at=(-2.3, 2.9, 3.6), mat=foam, seed=3, count=9)
    k.foam_growth("drip", (1.8, 1.4, 3.2), at=(-2.5, 3.1, 0.4), mat=foam, seed=8, count=5)
    k.foam_growth("pool", (3.4, 1.8, 0.8), at=(-2.2, 3.5, 0.0), mat=foam, seed=9, count=7)
    k.foam_growth("lime", (2.4, 1.8, 2.0), at=(-2.3, 3.2, 4.4), mat=foam_lime, seed=11, count=3)

    # Rubble from the corner on the ground in front, and roof tiles among it.
    k.rubble("rubble", (3.4, 1.6, 0.8), at=(-1.4, 3.8, 0.0), mat="wall", seed=2, count=6)
    k.rubble("rubble_c", (2.4, 1.4, 0.6), at=(-0.6, 3.9, 0.0), mat="base", seed=5, count=4)
    for i, (x, y, r) in enumerate(((-0.4, 4.1, 20), (-1.9, 4.3, -35), (0.2, 3.7, 70))):
        k.box(f"tile{i}", (0.5, 0.35, 0.06), at=(x, y, 0.12), rot=(8, -6, r), mat="roof", bevel=0.02)
