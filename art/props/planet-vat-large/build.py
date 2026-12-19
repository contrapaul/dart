"""Large processing vat: a 6 m round gunmetal vat on a riveted base ring.

Gunmetal panel walls with purple bands, glowing lime sludge just below
the rim under a ring rail, a ladder up one side and two fat pipes into
its side. Front faces +Y. Total size about 7 x 7 x 6 m.
"""

import math


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    light = k.mat("light", k.PL_METAL_L, "metal")
    band = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    purple = k.mat("purple", k.PURPLE, "painted", wear=0.2)
    sludge = k.mat("sludge", k.SLUDGE, "glow", glow=2)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")

    # Riveted base ring: a wide flat foot with a step up to the vat.
    k.lathe("base", [(0.0, 0.0), (3.45, 0.0), (3.45, 0.35), (3.3, 0.5),
                     (3.05, 0.55), (3.05, 0.75), (0.0, 0.75)], at=(0, 0, 0),
            mat=dark, verts=36)
    k.torus("base_stripe", 3.38, 0.09, at=(0, 0, 0.42), mat=stripe)
    # Vat body: rounded bottom, straight walls, slight rim flare.
    k.lathe("vat", [(0.0, 0.65), (2.2, 0.65), (2.85, 0.85), (3.0, 1.15),
                    (3.0, 5.05), (3.08, 5.25), (3.08, 5.4)], at=(0, 0, 0),
            mat=panel, verts=36)
    k.torus("rim", 3.08, 0.09, at=(0, 0, 5.38), mat=purple)
    # Lime sludge just below the rim.
    k.cyl("sludge", 2.82, 0.1, at=(0, 0, 5.05), mat=sludge, verts=32)
    # Purple bands with rivet rows, and teal trims between them.
    for z in (1.6, 3.0, 4.35):
        k.torus(f"band{z}", 3.02, 0.08, at=(0, 0, z), mat=band)
        for i in range(12):
            a = 2 * math.pi * i / 12
            k.sphere(f"rivet{z}_{i}", 0.055, at=(3.08 * math.cos(a), 3.08 * math.sin(a), z), mat=light, segments=6)
    k.torus("trim1", 3.03, 0.05, at=(0, 0, 2.3), mat=purple)
    k.torus("trim2", 3.03, 0.05, at=(0, 0, 3.68), mat=purple)
    # Foam bubbles rising on the sludge.
    foam = k.mat("foam", k.PURPLE, "foam")
    for (x, y, r) in ((0.8, 0.5, 0.22), (-1.0, -0.4, 0.18), (0.2, -1.1, 0.15), (-0.4, 1.2, 0.2)):
        k.sphere(f"bubble{x}_{y}", r, at=(x, y, 5.08 + r * 0.5), mat=sludge, segments=10)
    k.foam_growth("foam_a", (1.4, 1.2, 0.6), at=(1.2, -0.8, 5.1), mat=foam, seed=3, count=7)
    k.foam_growth("foam_b", (1.0, 1.0, 0.5), at=(-1.1, 1.0, 5.1), mat=k.mat("foam_l", k.LIME, "foam"), seed=6, count=6)
    # Ring rail: posts on the rim and two hoops above it.
    for i in range(12):
        a = 2 * math.pi * i / 12
        k.cyl(f"rail_post{i}", 0.06, 0.45, at=(3.08 * math.cos(a), 3.08 * math.sin(a), 5.68), mat=light, verts=10)
    k.torus("rail_low", 3.08, 0.055, at=(0, 0, 5.55), mat=light)
    k.torus("rail_top", 3.08, 0.055, at=(0, 0, 5.88), mat=light)
    # Ladder up the +X side, from the base ring to the rim.
    for s in (-1, 1):
        k.cyl(f"ladder_rail{s}", 0.05, 4.9, at=(3.18, s * 0.22, 2.9), mat=light, verts=10)
    for i in range(9):
        k.cyl(f"rung{i}", 0.045, 0.4, at=(3.18, 0, 0.7 + i * 0.55), rot=(90, 0, 0), mat=light, verts=10)
    # Two fat inlet pipes into the side: one from the front, one from the left.
    # Two fat inlet pipes: out of the side, bending down into the ground
    # (Claude's review: they were stubs ending in the air).
    k.pipe("pipe_front", [(1.1, 2.7, 3.4), (1.1, 3.25, 3.4), (1.1, 3.25, 0.2)], 0.3, mat=dark, verts=20)
    k.cyl("pipe_front_flange", 0.4, 0.12, at=(1.1, 3.0, 3.4), rot=(90, 0, 0), mat=light, verts=20)
    k.cyl("pipe_front_foot", 0.45, 0.2, at=(1.1, 3.25, 0.1), mat=purple, verts=20)
    k.pipe("pipe_left", [(-2.7, -0.9, 2.1), (-3.25, -0.9, 2.1), (-3.25, -0.9, 0.2)], 0.3, mat=dark, verts=20)
    k.cyl("pipe_left_flange", 0.4, 0.12, at=(-3.0, -0.9, 2.1), rot=(0, 90, 0), mat=light, verts=20)
    k.cyl("pipe_left_foot", 0.45, 0.2, at=(-3.25, -0.9, 0.1), mat=purple, verts=20)
    # Sludge lamps in a row of four on the base ring, plus a front outlet.
    for i, a in enumerate((0.4, 1.2, 2.0, 2.8)):
        k.sphere(f"lamp{i}", 0.14, at=(3.35 * math.cos(a), 3.35 * math.sin(a), 0.85), mat=sludge, segments=10)
    k.cyl("outlet", 0.2, 0.7, at=(0, 3.3, 0.5), rot=(90, 0, 0), mat=dark, verts=16)
    k.torus("wheel", 0.32, 0.05, at=(0, 3.68, 0.5), rot=(90, 0, 0), mat=purple)
