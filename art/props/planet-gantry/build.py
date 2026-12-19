"""Gantry walkway: a raised metal walkway, 4 m along X, 2 m wide.

The deck sits 2.5 m up (the catalogue height is 3.5 m, so the 1 m rails
reach exactly the top). Four braced legs, a grate deck, purple top bars
on both long sides, open at both ends.
"""


def build(k):
    deck_m = k.mat("deck", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    metal = k.mat("metal", k.PL_METAL_D, "painted", wear=0.3)
    light = k.mat("light", k.PL_METAL_L, "metal")
    purple = k.mat("purple", k.PURPLE, "painted", wear=0.2)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    lamp_m = k.mat("lamp", k.SLUDGE, "glow", glow=2.5)

    # Legs and feet.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"foot{sx}{sy}", (0.42, 0.3, 0.1), at=(sx * 1.78, sy * 0.85, 0.05), mat=metal, bevel=0.03)
            k.box(f"leg{sx}{sy}", (0.18, 0.18, 2.36), at=(sx * 1.78, sy * 0.85, 1.28), mat=deck_m, bevel=0.03)
    # Cross bars and diagonal braces between the legs.
    for sy in (-1, 1):
        for z in (0.8, 1.7):
            k.box(f"xbar{sy}{z}", (3.88, 0.1, 0.1), at=(0, sy * 0.85, z), mat=metal, bevel=0.02)
    for sx in (-1, 1):
        k.box(f"diag{sx}a", (0.1, 2.4, 0.1), at=(sx * 1.78, 0, 1.05), rot=(45, 0, 0), mat=metal, bevel=0.02)
        k.box(f"diag{sx}b", (0.1, 2.4, 0.1), at=(sx * 1.78, 0, 1.05), rot=(-45, 0, 0), mat=metal, bevel=0.02)
    # Beams under the deck and a hazard stripe edge.
    for sy in (-1, 1):
        k.box(f"beam{sy}", (4.0, 0.14, 0.16), at=(0, sy * 0.85, 2.38), mat=metal, bevel=0.02)
    k.box("stripe", (4.0, 1.96, 0.08), at=(0, 0, 2.34), mat=stripe, bevel=0.02)
    # Grate deck: base plate with slats across it.
    k.box("deck", (4.0, 2.0, 0.12), at=(0, 0, 2.44), mat=deck_m, bevel=0.02)
    for i, x in enumerate(range(-19, 20, 4)):
        k.box(f"slat{i}", (0.06, 2.0, 0.04), at=(x / 10, 0, 2.52), mat=light, bevel=0.01)
    # Rails on both long sides, open at both ends.
    for sy in (-1, 1):
        for x in (-1.9, -0.95, 0.0, 0.95, 1.9):
            k.box(f"post{sy}{x:+.2f}", (0.09, 0.09, 1.0), at=(x, sy * 0.94, 3.0), mat=metal, bevel=0.02)
        k.box(f"top{sy}", (4.0, 0.1, 0.12), at=(0, sy * 0.94, 3.44), mat=purple, bevel=0.04)
        k.cyl(f"mid{sy}", 0.05, 4.0, at=(0, sy * 0.94, 3.05), rot=(0, 90, 0), mat=light, verts=12)
        for x in (-1.3, 0.0, 1.3):
            k.sphere(f"lamp{sy}{x:+.1f}", 0.09, at=(x, sy * 0.94, 3.22), mat=lamp_m, segments=12, scale=(1, 0.6, 1))
