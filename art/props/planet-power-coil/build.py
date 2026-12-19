"""Power coil: tall generator, glowing mint coil rings round a gunmetal
column on a vented base, domed cap with a lamp, thick cables at the base.
Front at +Y. Size 3 x 3 x 5 m.
"""


def build(k):
    metal = k.mat("metal", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.2)
    trim = k.mat("trim", k.PL_METAL_L, "metal")
    purple = k.mat("purple", k.PURPLE_D, "painted", wear=0.3)
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    coil = k.mat("coil", k.SLUDGE_MINT, "glow", glow=2.0)
    lamp = k.mat("lamp", k.SLUDGE, "glow", glow=2.5)
    cable = k.mat("cable", k.PL_ROCK_D, "rubber")

    k.box("foot", (3.0, 3.0, 0.35), at=(0, 0, 0.175), mat=rock, bevel=0.06)
    k.box("base", (2.5, 2.5, 0.45), at=(0, 0, 0.575), mat=metal, bevel=0.04)
    k.box("stripe", (2.5, 2.5, 0.18), at=(0, 0, 0.86), mat=stripe, bevel=0.02)
    k.box("plate", (2.1, 2.1, 0.25), at=(0, 0, 1.07), mat=dark, bevel=0.04)
    k.cyl("column", 0.32, 3.4, at=(0, 0, 2.9), mat=metal, verts=24, bevel=0.03)
    k.cyl("column_base", 0.5, 0.3, at=(0, 0, 1.3), mat=dark, verts=24, bevel=0.03)
    for i, z in enumerate((1.55, 2.13, 2.71, 3.29, 3.87, 4.45)):
        k.torus(f"coil{i}", 1.05, 0.14, at=(0, 0, z), mat=coil)
    k.lathe("cap", [(0.0, 0.0), (0.95, 0.0), (1.0, 0.18), (0.85, 0.38),
                    (0.55, 0.55), (0.22, 0.64), (0.0, 0.66)], at=(0, 0, 4.25), mat=dark, verts=24)
    k.cyl("lamp_post", 0.08, 0.2, at=(0, 0, 4.88), mat=trim, verts=12)
    k.sphere("lamp", 0.12, at=(0, 0, 4.88), mat=lamp, segments=12)
    # Purple trim ring under the cap and metal rims under two coils.
    k.torus("cap_trim", 1.0, 0.06, at=(0, 0, 4.28), mat=purple)
    for i, z in enumerate((2.13, 3.87)):
        k.torus(f"rim{i}", 1.05, 0.06, at=(0, 0, z - 0.22), mat=trim)
    # Four struts from the plate out to the lowest coil.
    for a, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        k.box(f"strut{a}", (0.12, 0.12, 0.9), at=(sx * 0.78, sy * 0.78, 1.35), rot=(0, 0, 0), mat=dark, bevel=0.02)
    # Vent slats on all four faces of the base, three rows each.
    for f in range(4):
        for i in range(3):
            x = -0.6 + i * 0.6
            if f == 0:
                k.box(f"vent{f}_{i}", (0.4, 0.06, 0.12), at=(x, 1.24, 0.58), mat=dark, bevel=0.01)
            elif f == 1:
                k.box(f"vent{f}_{i}", (0.4, 0.06, 0.12), at=(x, -1.24, 0.58), mat=dark, bevel=0.01)
            elif f == 2:
                k.box(f"vent{f}_{i}", (0.06, 0.4, 0.12), at=(1.24, x, 0.58), mat=dark, bevel=0.01)
            else:
                k.box(f"vent{f}_{i}", (0.06, 0.4, 0.12), at=(-1.24, x, 0.58), mat=dark, bevel=0.01)
    # Bolts around the plate, rows of four on each face.
    for f in range(4):
        for i in range(4):
            t = -0.78 + i * 0.52
            if f == 0:
                k.cyl(f"bolt{f}_{i}", 0.045, 0.05, at=(t, 1.06, 1.2), rot=(90, 0, 0), mat=trim, verts=8)
            elif f == 1:
                k.cyl(f"bolt{f}_{i}", 0.045, 0.05, at=(t, -1.06, 1.2), rot=(90, 0, 0), mat=trim, verts=8)
            elif f == 2:
                k.cyl(f"bolt{f}_{i}", 0.045, 0.05, at=(1.06, t, 1.2), rot=(0, 90, 0), mat=trim, verts=8)
            else:
                k.cyl(f"bolt{f}_{i}", 0.045, 0.05, at=(-1.06, t, 1.2), rot=(0, 90, 0), mat=trim, verts=8)
    # Thick cables from the base out to the foot edge, front and sides.
    k.pipe("cable_front", [(0.7, 1.0, 0.5), (0.7, 1.28, 0.25), (0.7, 1.38, 0.12)], 0.09, mat=cable)
    k.pipe("cable_side", [(1.0, -0.4, 0.5), (1.28, -0.4, 0.25), (1.38, -0.4, 0.12)], 0.09, mat=cable)
    k.pipe("cable_back", [(-0.7, -1.0, 0.5), (-0.7, -1.28, 0.25), (-0.7, -1.38, 0.12)], 0.09, mat=cable)
