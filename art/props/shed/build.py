"""Small shed: plank walls, sloped roof, closed door on the front (+Y), one small window."""


def build(k):
    plank = k.mat("plank", k.WOOD, "wood", colour2=k.WOOD_D, axis="Z")
    trim = k.mat("trim", k.ORANGE_D, "painted", wear=0.4)
    steel = k.mat("steel", k.STEEL_D, "metal")
    roofm = k.mat("roof", k.TEAL, "painted", wear=0.3)
    conc = k.mat("conc", k.CONCRETE, "concrete")
    door = k.mat("door", k.ORANGE, "painted", wear=0.5)
    glass = k.mat("glass", k.CORE, "glow", glow=1)

    # Foundation and walls.
    k.box("footing", (2.8, 2.8, 0.16), at=(0, 0, 0.08), mat=conc, bevel=0.02)
    k.box("walls", (2.6, 2.6, 1.84), at=(0, 0, 1.08), mat=plank, bevel=0.02)
    # Corner posts.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"post{sx}{sy}", (0.14, 0.14, 1.84), at=(sx * 1.23, sy * 1.23, 1.08), mat=trim, bevel=0.02)
    # Trim band around the top of the walls.
    k.box("band", (2.7, 2.7, 0.12), at=(0, 0, 1.94), mat=trim, bevel=0.02)

    # Sloped roof: high at the back (-Y), low over the front (+Y).
    k.wedge("roof", (2.95, 3.0, 0.9), at=(0, 0, 2.45), rot=(0, 0, 180), mat=roofm, bevel=0.02)
    k.box("ridge", (3.0, 0.24, 0.1), at=(0, -1.4, 2.95), mat=trim, bevel=0.02)
    # Barge boards along the two sloped edges (slope angle atan(0.9/3.0)).
    ang = -16.7
    for sx in (-1, 1):
        k.box(f"barge{sx}", (0.09, 3.2, 0.14), at=(sx * 1.48, 0, 2.45), rot=(ang, 0, 0), mat=trim, bevel=0.01)
    # Battens across the roof slope.
    for y, z in ((0.75, 2.27), (0.0, 2.49), (-0.75, 2.72)):
        k.box(f"batten{y}", (2.9, 0.1, 0.05), at=(0, y, z), rot=(ang, 0, 0), mat=roofm, bevel=0.01)

    # Closed door on the front (+Y), standing on the footing.
    k.box("door", (0.9, 0.08, 1.7), at=(-0.55, 1.32, 1.01), mat=door, bevel=0.02)
    for s in (-1, 1):
        k.box(f"jamb{s}", (0.1, 0.1, 1.82), at=(-0.55 + s * 0.5, 1.32, 1.07), mat=trim, bevel=0.01)
    k.box("lintel", (1.1, 0.1, 0.12), at=(-0.55, 1.32, 1.92), mat=trim, bevel=0.01)
    k.sphere("handle", 0.05, at=(-0.2, 1.38, 1.0), mat=steel, segments=12)
    for z in (0.55, 1.55):
        k.box(f"hinge{z}", (0.05, 0.05, 0.18), at=(-0.98, 1.37, z), mat=steel, bevel=0.01)

    # One small window on the right (+X) wall.
    k.box("wframe", (0.08, 0.72, 0.72), at=(1.32, 0.1, 1.3), mat=trim, bevel=0.01)
    k.box("glass", (0.04, 0.56, 0.56), at=(1.35, 0.1, 1.3), mat=glass)
    k.box("wmuntv", (0.05, 0.06, 0.56), at=(1.36, 0.1, 1.3), mat=trim)
    k.box("wmunth", (0.05, 0.56, 0.06), at=(1.36, 0.1, 1.3), mat=trim)
    k.box("wsill", (0.16, 0.84, 0.07), at=(1.34, 0.1, 0.91), mat=trim, bevel=0.01)

    # Interest on the other sides: X-brace on the back, one brace on the left, a round vent.
    for s in (-1, 1):
        k.box(f"backbrace{s}", (2.5, 0.06, 0.1), at=(0, -1.33, 1.08), rot=(0, s * 45, 0), mat=trim, bevel=0.01)
    k.box("sidebrace", (0.07, 3.1, 0.1), at=(-1.33, 0, 1.08), rot=(35.3, 0, 0), mat=trim, bevel=0.01)
    k.cyl("vent", 0.15, 0.08, at=(1.0, -1.34, 0.55), rot=(90, 0, 0), mat=steel, verts=16, bevel=0.01)
