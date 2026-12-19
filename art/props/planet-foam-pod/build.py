"""Foam pod: a 1.2 m capsule on a round metal base.

Rounded metal caps top and bottom, four thick posts, a glowing mint core
with a purple foam lump floating in it. Front at +Y.
"""


def build(k):
    metal = k.mat("metal", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    trim = k.mat("trim", k.PL_METAL_L, "metal")
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    core_m = k.mat("core", k.SLUDGE_MINT, "glow", glow=2.0)
    foam = k.mat("foam", k.PURPLE, "foam")

    # Round base and a dark plinth ring on top of it.
    k.cyl("base", 0.8, 0.25, at=(0, 0, 0.125), mat=metal, verts=24, bevel=0.04)
    k.tube("base_rim", 0.8, 0.72, 0.12, at=(0, 0, 0.28), mat=trim, verts=24)
    k.cyl("plinth", 0.68, 0.14, at=(0, 0, 0.32), mat=dark, verts=24, bevel=0.03)

    # Capsule caps: short metal cylinders with squashed spheres closing them.
    k.cyl("cap_lo", 0.6, 0.4, at=(0, 0, 0.59), mat=metal, verts=24, bevel=0.03)
    k.sphere("cap_lo_top", 0.6, at=(0, 0, 0.79), mat=metal, scale=(1, 1, 0.45), segments=12)
    k.cyl("cap_hi", 0.6, 0.4, at=(0, 0, 2.41), mat=metal, verts=24, bevel=0.03)
    k.sphere("cap_hi_top", 0.6, at=(0, 0, 2.73), mat=metal, scale=(1, 1, 0.45), segments=12)
    k.cyl("rim_lo", 0.63, 0.09, at=(0, 0, 0.79), mat=trim, verts=24, bevel=0.02)
    k.cyl("rim_hi", 0.63, 0.09, at=(0, 0, 2.41), mat=trim, verts=24, bevel=0.02)

    # Four thick posts joining the caps, with a mid band ring.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"post{sx}{sy}", 0.11, 1.7, at=(sx * 0.46, sy * 0.46, 1.6),
                   mat=metal, verts=12, bevel=0.02)
    k.tube("band", 0.65, 0.58, 0.1, at=(0, 0, 2.05), mat=k.mat("band", k.PURPLE_D, "painted", wear=0.3), verts=24)

    # Thinner glowing mint core, with a purple foam lump round it in front.
    k.cyl("core", 0.25, 1.55, at=(0, 0, 1.6), mat=core_m, verts=16)
    k.foam_growth("lump", (0.8, 0.8, 0.7), at=(0, 0, 1.15), mat=foam, seed=3, count=7)

    # Thick rubber cables from the base ring out along the ground to the back.
    cable_teal = k.mat("cable_teal", k.TEAL, "rubber")
    cable_purple = k.mat("cable_purple", k.PURPLE, "rubber")
    k.pipe("cable_a", [(0.35, -0.65, 0.09), (0.4, -1.3, 0.06)], 0.05, mat=cable_teal)
    k.pipe("cable_b", [(0.0, -0.72, 0.09), (0.0, -1.35, 0.06)], 0.05, mat=cable_purple)
    k.pipe("cable_c", [(-0.35, -0.65, 0.09), (-0.4, -1.3, 0.06)], 0.05, mat=cable_teal)
