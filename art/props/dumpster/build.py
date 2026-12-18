"""Dumpster: big lime-green bin, sloped lid in two halves, side pockets, small wheels."""


def build(k):
    paint = k.mat("lime", k.LIME, "painted", wear=0.35)
    dark = k.mat("limeDark", k.LIME_D, "painted", wear=0.4)
    steel = k.mat("steel", k.STEEL, "metal", wear=0.3)
    rubber = k.mat("rubber", k.CHARCOAL, "rubber")
    ink = k.mat("ink", k.CHARCOAL, "painted")

    # Wheels on the ground, chassis rails on top of them.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"wheel{sx}{sy}", 0.11, 0.09, at=(sx * 0.7, sy * 0.44, 0.11),
                  rot=(0, 90, 0), mat=rubber, verts=16, bevel=0.01)
    for sy in (-1, 1):
        k.box(f"rail{sy}", (1.8, 0.1, 0.1), at=(0, sy * 0.44, 0.16), mat=steel, bevel=0.01)

    # Body and rim.
    k.box("body", (1.88, 1.14, 0.9), at=(0, 0, 0.66), mat=paint, bevel=0.03)
    k.box("rim", (1.96, 1.22, 0.09), at=(0, 0, 1.115), mat=dark, bevel=0.02)

    # Side pockets.
    for sx in (-1, 1):
        k.box(f"pocket{sx}", (0.09, 0.66, 0.5), at=(sx * 0.955, 0, 0.6), mat=dark, bevel=0.02)

    # Trim bands low on all four sides.
    for s in (-1, 1):
        k.box(f"bandX{s}", (1.88, 0.04, 0.12), at=(0, s * 0.58, 0.33), mat=dark, bevel=0.01)
        k.box(f"bandY{s}", (0.04, 1.14, 0.12), at=(s * 0.95, 0, 0.33), mat=dark, bevel=0.01)

    # Sloped lid in two halves, high at the centre hinge.
    k.wedge("lidL", (1.18, 0.94, 0.1), at=(-0.47, 0, 1.21), rot=(0, 0, -90), mat=paint)
    k.wedge("lidR", (1.18, 0.94, 0.1), at=(0.47, 0, 1.21), rot=(0, 0, 90), mat=paint)
    k.cyl("hinge", 0.045, 1.9, at=(0, 0, 1.25), rot=(0, 90, 0), mat=steel, verts=16)

    # Front: latch bar and handle on the body, grips on the lid fronts.
    k.box("latch", (0.1, 0.05, 0.55), at=(0, 0.615, 0.72), mat=ink, bevel=0.01)
    k.box("latchHandle", (0.22, 0.05, 0.07), at=(0, 0.635, 0.5), mat=steel, bevel=0.01)
    for sx in (-1, 1):
        k.box(f"lidGrip{sx}", (0.3, 0.06, 0.06), at=(sx * 0.47, 0.6, 1.19), mat=ink, bevel=0.01)

    # Back: two vent panels so the back is not blank.
    for sx in (-1, 1):
        k.box(f"vent{sx}", (0.3, 0.04, 0.18), at=(sx * 0.4, -0.585, 0.85), mat=steel, bevel=0.01)
