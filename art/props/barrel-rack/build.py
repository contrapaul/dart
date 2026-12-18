"""Barrel rack: a steel rack holding four barrels on their sides, two levels."""


def build(k):
    steel = k.mat("steel", k.STEEL, "painted", wear=0.4)
    dark = k.mat("dark", k.STEEL_D, "metal")
    barrel = k.mat("barrel", k.ORANGE, "plastic")
    stripe = k.mat("stripe", k.ORANGE, "stripes")

    # Four corner posts and feet. Overall 2.4 x 1.0 x 1.9.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"post{sx}{sy}", (0.1, 0.1, 1.9), at=(sx * 1.15, sy * 0.45, 0.95), mat=steel, bevel=0.02)
            k.box(f"foot{sx}{sy}", (0.2, 0.2, 0.06), at=(sx * 1.10, sy * 0.40, 0.03), mat=dark, bevel=0.02)

    # Top frame: two X rails and two Y rails tying the posts together.
    for sy in (-1, 1):
        k.box(f"topx{sy}", (2.2, 0.1, 0.1), at=(0, sy * 0.45, 1.85), mat=steel, bevel=0.02)
    for sx in (-1, 1):
        k.box(f"topy{sx}", (0.1, 0.8, 0.1), at=(sx * 1.15, 0, 1.85), mat=steel, bevel=0.02)

    # Two levels of support rails (along X) with cross braces (along Y) under them.
    for level, rz in enumerate((0.15, 0.85)):
        for sy in (-1, 1):
            k.box(f"rail{level}{sy}", (2.2, 0.1, 0.1), at=(0, sy * 0.15, rz), mat=steel, bevel=0.02)
        for cx in (-1.0, 0.0, 1.0):
            k.box(f"cross{level}{cx:.0f}", (0.08, 0.4, 0.08), at=(cx, 0, rz - 0.09), mat=steel, bevel=0.01)

    # Side braces between the posts, above the top level.
    for sx in (-1, 1):
        k.box(f"brace{sx}", (0.08, 0.8, 0.08), at=(sx * 1.15, 0, 1.55), mat=steel, bevel=0.01)

    # Four barrels on their sides: lathed profile along X, two per level.
    profile = [(0, -0.45), (0.24, -0.45), (0.29, -0.22), (0.30, 0),
               (0.29, 0.22), (0.24, 0.45), (0, 0.45)]
    for level, bz in enumerate((0.50, 1.20)):
        for bx in (-0.55, 0.55):
            k.lathe(f"barrel{level}{bx:+.0f}", profile, at=(bx, 0, bz), rot=(0, 90, 0), mat=barrel, verts=16)
            # Steel bands around each barrel.
            for s in (-1, 1):
                k.torus(f"band{level}{bx:+.0f}{s}", 0.30, 0.025, at=(bx + s * 0.25, 0, bz), rot=(0, 90, 0), mat=dark, major=16, minor=8)
            # End hubs on both ends.
            for s in (-1, 1):
                k.cyl(f"hub{level}{bx:+.0f}{s}", 0.10, 0.06, at=(bx + s * 0.47, 0, bz), rot=(0, 90, 0), mat=dark, verts=12)

    # Hazard stripe trim plate on the front (+Y) face, tied between the posts.
    k.box("trim", (2.2, 0.04, 0.16), at=(0, 0.47, 0.30), mat=stripe, bevel=0.01)
