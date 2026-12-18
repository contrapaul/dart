"""Giant toy car: chunky rounded body, big round wheels, dark window insets.

Front faces +Y. Total size about 2.2 x 4.0 x 1.6 metres, bottom at z 0.
"""


def build(k):
    body = k.mat("body", k.RED, "plastic")
    rubber = k.mat("tyre", k.INK, "rubber")
    glass = k.mat("glass", "#1d1a2e", "plastic")
    trim = k.mat("trim", k.CREAM, "plastic")
    steel = k.mat("steel", k.STEEL, "metal")

    # Wheels: big round rubber discs on the X axis, with cream hubcaps.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"wheel{sx}{sy}", 0.35, 0.24, at=(sx * 0.93, sy * 1.25, 0.35),
                  rot=(0, 90, 0), mat=rubber, verts=16, bevel=0.02)
            k.cyl(f"hub{sx}{sy}", 0.16, 0.28, at=(sx * 0.93, sy * 1.25, 0.35),
                  rot=(0, 90, 0), mat=trim, verts=12, bevel=0.01)

    # Main body block, chunky and rounded.
    k.box("body", (2.0, 3.6, 0.6), at=(0, 0, 0.7), mat=body, bevel=0.09)
    # Cabin on top, pushed slightly back so the hood reads long.
    k.box("cabin", (1.5, 1.7, 0.58), at=(0, -0.1, 1.29), mat=body, bevel=0.12)

    # Windows as dark insets: front, back and one per side.
    k.box("win-front", (1.3, 0.12, 0.4), at=(0, 0.72, 1.28), mat=glass, bevel=0.03)
    k.box("win-back", (1.3, 0.12, 0.4), at=(0, -0.92, 1.28), mat=glass, bevel=0.03)
    for s in (-1, 1):
        k.box(f"win-side{s}", (0.08, 1.3, 0.4), at=(s * 0.74, -0.1, 1.28), mat=glass, bevel=0.03)

    # Simple bumpers front and back.
    k.box("bumper-front", (2.14, 0.2, 0.24), at=(0, 1.88, 0.42), mat=steel, bevel=0.04)
    k.box("bumper-back", (2.14, 0.2, 0.24), at=(0, -1.88, 0.42), mat=steel, bevel=0.04)

    # Headlights on the front, tail lights on the back.
    tailmat = k.mat("tail", k.RED_D, "plastic", glow=1)
    for s in (-1, 1):
        k.sphere(f"head{s}", 0.13, at=(s * 0.66, 1.8, 0.78), mat=trim, segments=12)
        k.box(f"tail{s}", (0.22, 0.1, 0.16), at=(s * 0.66, -1.82, 0.78), mat=tailmat, bevel=0.02)

    # Cream side trim band along the body, one per side.
    for s in (-1, 1):
        k.box(f"trim{s}", (0.08, 3.4, 0.14), at=(s * 0.98, 0, 0.62), mat=trim, bevel=0.02)

    # Small exhaust pipe at the back.
    k.cyl("exhaust", 0.07, 0.3, at=(0.4, -1.85, 0.32), rot=(90, 0, 0), mat=steel, verts=12, bevel=0.01)

    # Roof cap on the cabin, a flat plate for a second look from above.
    k.box("roof", (1.1, 1.3, 0.08), at=(0, -0.1, 1.56), mat=trim, bevel=0.03)
