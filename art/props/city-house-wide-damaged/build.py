"""Corner house, damaged: built on the approved city-house-wide with k.base.

The garage shutter is torn half off, a third of the wing roof is broken out
with purple foam pushing up through the hole, the wing front wall below the
hole is broken open with foam spilling down to the ground, the front windows
are broken, a back upper window is knocked out with foam in it, the back
downpipe is gone, and rubble and foam lie at the base.
"""


def build(k):
    p = k.base("city-house-wide")
    foam = k.mat("foam", k.PURPLE, "foam")
    foam_lime = k.mat("foam_lime", k.LIME, "foam")

    # Garage: the shutter is torn half off. The top slats stay hanging, the
    # torn panel droops, a piece lies on the ground in front.
    for n in ("shutter", "slat0", "slat1", "slat2"):
        if n in p:
            k.drop(p[n])
    k.box("shutter_torn", (2.2, 0.08, 1.1), at=(3.3, 2.42, 1.95), rot=(8, 0, 0), mat="shutter", bevel=0.02)
    k.box("shutter_down", (2.0, 0.08, 1.1), at=(3.7, 3.35, 0.5), rot=(58, 0, 12), mat="shutter", bevel=0.02)
    k.box("slat_loose", (2.2, 0.05, 0.07), at=(-1.2, 4.1, 0.18), rot=(0, 6, -15), mat="dark", bevel=0.01)

    # A big hole in the wing roof (about a third of it gone) and a bite out
    # of the wing front wall below it, with the trim band broken too.
    k.cut(p["wing_roof"], k.rock("roof_break", (3.0, 2.6, 2.4), at=(3.45, 0.9, 3.9), seed=7, rough=0.4, detail=2))
    k.cut(p["walls_wing"], k.rock("wfront_break", (2.2, 1.6, 2.0), at=(3.3, 2.6, 2.3), seed=6, rough=0.4, detail=2))
    k.cut(p["wing_fascia"], k.rock("fascia_break", (2.0, 1.2, 0.9), at=(3.3, 2.6, 3.15), seed=11, rough=0.4, detail=1))

    # Foam: a big mass pushing up out of the roof hole, a tongue spilling
    # out of the broken wall down to the ground, a spread on the ground in
    # front, and one small lime growth on top of the mass.
    k.foam_growth("growth", (3.0, 2.4, 2.4), at=(3.45, 0.9, 3.3), mat=foam, seed=3, count=10)
    k.foam_growth("spill", (2.0, 1.4, 2.4), at=(3.3, 3.1, 0.3), mat=foam, seed=8, count=6)
    k.foam_growth("spread", (3.0, 1.6, 0.6), at=(3.4, 3.5, 0.0), mat=foam, seed=9, count=7)
    k.foam_growth("lime", (1.2, 1.0, 1.0), at=(3.5, 0.7, 3.8), mat=foam_lime, seed=5, count=3)

    # Broken windows: glass and frames gone from the two front uppers and the
    # wing window, a jagged hole in the main wall at fw3, a bite on the wing
    # right wall, and one back upper window knocked out with foam in it.
    for n in ("fw3_glass", "fw3_mull", "fw3_track", "fw4_glass", "fw4_mull", "fw4_track",
              "gw1_glass", "gw1_track", "bw2_glass", "bw2_mull", "bw2_track", "bw2_sill"):
        if n in p:
            k.drop(p[n])
    k.cut(p["walls_main"], k.rock("wall_break", (1.9, 0.9, 1.5), at=(-3.4, 3.4, 4.6), seed=4, rough=0.4, detail=2))
    k.cut(p["walls_wing"], k.rock("wing_break", (0.8, 1.4, 1.2), at=(4.6, -1.6, 1.9), seed=6, rough=0.4, detail=2))
    k.foam_growth("bw2_foam", (0.9, 0.7, 0.8), at=(0.6, -3.7, 4.3), mat=foam, seed=12, count=4)

    # The front downpipe is bent loose and hanging; the back one is gone.
    for name in list(p):
        if name.split(".")[0] in ("pipe_fl", "pipe_br"):
            k.drop(p[name])
    k.cyl("pipe_bent", 0.06, 6.0, at=(-4.32, 3.60, 3.0), rot=(6, 0, 0), mat="trim", verts=12)

    # Rubble at the foot of the broken wall, in the wall and plinth materials,
    # three loose roof tiles among it, and rubble under the front hole.
    k.rubble("rubble", (2.4, 1.4, 0.7), at=(3.0, 3.1, 0.0), mat="wall", seed=2, count=5)
    k.rubble("rubble_b", (1.8, 1.2, 0.5), at=(4.1, 3.5, 0.0), mat="base", seed=5, count=4)
    for i, (x, y, r) in enumerate(((2.6, 3.9, 20), (3.9, 3.0, -35), (3.2, 4.2, 70))):
        k.box(f"tile{i}", (0.5, 0.35, 0.06), at=(x, y, 0.12), rot=(8, -6, r), mat="roof", bevel=0.02)
    k.rubble("rubble_w", (1.8, 1.2, 0.5), at=(-3.4, 3.9, 0.0), mat="wall", seed=8, count=4)
