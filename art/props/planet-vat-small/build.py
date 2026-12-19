"""Small processing vat: a 3 m round gunmetal vat on four stubby legs.

Gunmetal panel walls with riveted purple bands, glowing mint sludge just
below the rim under a ring rail, a valve wheel and an outlet pipe at the
front foot. Front faces +Y. Total size 3.5 x 3.5 x 3.5 m.
"""


import math


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    light = k.mat("light", k.PL_METAL_L, "metal")
    band = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    purple = k.mat("purple", k.PURPLE, "painted", wear=0.2)
    sludge = k.mat("sludge", k.SLUDGE_MINT, "glow", glow=2)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    foam = k.mat("foam", k.PURPLE, "foam")
    foam_m = k.mat("foam_mint", k.SLUDGE_MINT, "foam", glow=1.5)

    # Four stubby legs with foot pads, and a base ring tying them to the vat.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"leg{sx}{sy}", 0.22, 0.6, at=(sx * 1.05, sy * 1.05, 0.3), mat=dark, verts=16)
            k.cyl(f"foot{sx}{sy}", 0.34, 0.12, at=(sx * 1.05, sy * 1.05, 0.06), mat=dark, verts=16, bevel=0.02)
    k.torus("base_ring", 1.42, 0.09, at=(0, 0, 0.55), mat=dark)
    # Vat body: rounded bottom, straight walls, slight rim flare.
    k.lathe("vat", [(0.0, 0.55), (0.9, 0.55), (1.38, 0.68), (1.5, 0.9),
                    (1.5, 2.95), (1.56, 3.05), (1.56, 3.15)], at=(0, 0, 0), mat=panel, verts=28)
    k.torus("rim", 1.52, 0.07, at=(0, 0, 3.12), mat=purple)
    # Riveted bands around the body.
    for z in (1.25, 2.1):
        k.torus(f"band{z}", 1.53, 0.07, at=(0, 0, z), mat=band)
        for i in range(8):
            a = 2 * math.pi * i / 8
            k.sphere(f"rivet{z}_{i}", 0.05, at=(1.56 * math.cos(a), 1.56 * math.sin(a), z), mat=light, segments=6)
    # Hazard stripe ring above the foot.
    k.torus("stripe_ring", 1.44, 0.06, at=(0, 0, 0.78), mat=stripe)
    # Mint sludge just below the rim, with foam bubbles on it.
    k.cyl("sludge", 1.38, 0.08, at=(0, 0, 2.95), mat=sludge, verts=24)
    for (x, y, r) in ((0.55, 0.35, 0.16), (-0.6, -0.3, 0.13), (0.1, -0.7, 0.11)):
        k.sphere(f"bubble{x}_{y}", r, at=(x, y, 2.99 + r * 0.4), mat=foam_m, segments=10)
    k.sphere("foam_lump", 0.22, at=(-0.35, 0.55, 3.05), mat=foam, segments=10)
    # Ring rail: posts on the rim and two hoops above it.
    for i in range(8):
        a = 2 * 3.14159 * i / 8
        k.cyl(f"rail_post{i}", 0.06, 0.3, at=(1.52 * math.cos(a), 1.52 * math.sin(a), 3.29), mat=light, verts=10)
    k.torus("rail_top", 1.52, 0.055, at=(0, 0, 3.44), mat=light)
    # Front outlet pipe at the foot, with a valve wheel on its end.
    k.cyl("outlet", 0.16, 0.4, at=(0, 1.45, 0.45), rot=(90, 0, 0), mat=dark, verts=16)
    k.cyl("outlet_flange", 0.24, 0.08, at=(0, 1.32, 0.45), rot=(90, 0, 0), mat=light, verts=16)
    k.cyl("outlet_nozzle", 0.2, 0.1, at=(0, 1.62, 0.45), rot=(90, 0, 0), mat=light, verts=16)
    k.torus("wheel", 0.28, 0.05, at=(0, 1.7, 0.45), rot=(90, 0, 0), mat=purple)
    for j in range(3):
        k.box(f"spoke{j}", (0.5, 0.06, 0.07), at=(0, 1.7, 0.45), rot=(0, j * 60, 0), mat=purple, bevel=0.01)
