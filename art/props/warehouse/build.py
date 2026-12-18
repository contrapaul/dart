"""Warehouse front: a panelled block, shallow gable roof, big shutter door and a
person door on the front, high window strips round the top, steel pilasters."""


def build(k):
    wall = k.mat("wall", k.CREAM, "panel", colour2=k.CONCRETE_D)
    plinth = k.mat("plinth", k.CONCRETE, "concrete")
    roof = k.mat("roof", k.ORANGE_D, "metal", axis="X")
    trim = k.mat("trim", k.STEEL_D, "painted", wear=0.3)
    glass = k.mat("glass", k.INK, "painted")
    teal = k.mat("teal", k.TEAL_D, "painted")
    door = k.mat("door", k.ORANGE, "plastic", wear=0.4)

    # Body: 12 x 8 block, walls to 5.5 m on a 0.45 m concrete plinth.
    wallb = k.box("wall", (12, 8, 5.5), at=(0, 0, 2.75), mat=wall, bevel=0.03)
    plinthb = k.box("plinth", (12.2, 8.2, 0.45), at=(0, 0, 0.225), mat=plinth, bevel=0.03)
    # Two front openings cut clear down to the floor, through wall and plinth.
    # Shutter 4.4 x 4.0 at x -2.9, person door 3.0 x 3.5 at x +3.0.
    for cw, ch, cx, cz in ((4.4, 4.0, -2.9, 2.0), (3.0, 3.5, 3.0, 1.75)):
        k.cut(wallb, k.box("cut", (cw, 5.0, ch), at=(cx, 6.0, cz), mat=wall))
        k.cut(plinthb, k.box("cut", (cw, 5.0, ch), at=(cx, 6.0, cz), mat=plinth))

    # Shallow gable roof: ridge along Y, apex at 6.9 m under a ridge cap to 7.0.
    k.prism("roof", [(-6.3, 5.45), (6.3, 5.45), (0, 6.9)], 8.2, mat=roof, bevel=0.04)
    k.box("ridge", (0.5, 8.3, 0.22), at=(0, 0, 6.88), mat=trim, bevel=0.03)
    for s in (-1, 1):
        k.box(f"eave{s}", (0.3, 8.3, 0.35), at=(s * 6.2, 0, 5.5), mat=trim, bevel=0.02)
    # Teal band tying wall to roof, just above the window strips.
    k.box("band", (12.24, 8.24, 0.28), at=(0, 0, 5.36), mat=teal, bevel=0.02)
    # Round vent on the front gable.
    k.cyl("gablevent", 0.32, 0.3, at=(0, 4.05, 6.1), rot=(90, 0, 0), mat=trim, verts=16, bevel=0.02)

    # Steel pilasters: two front, two per side, two back.
    for s in (-1, 1):
        k.box(f"pilF{s}", (0.32, 0.24, 5.5), at=(s * 5.72, 4.0, 2.75), mat=trim, bevel=0.02)
        k.box(f"pilB{s}", (0.32, 0.24, 5.5), at=(s * 4.9, -4.0, 2.75), mat=trim, bevel=0.02)
        for t in (-1, 1):
            k.box(f"pilS{s}{t}", (0.24, 0.32, 5.5), at=(s * 6.0, t * 3.2, 2.75), mat=trim, bevel=0.02)

    # High window strips on every side, steel mullions dividing the panes.
    k.box("winF", (10.6, 0.12, 0.76), at=(0, 3.98, 4.88), mat=glass)
    for s in (-1, 1):
        k.box(f"mulF{s}", (0.14, 0.2, 0.86), at=(s * 1.77, 3.98, 4.88), mat=trim)
        k.box(f"winS{s}", (0.12, 5.0, 0.76), at=(s * 6.02, 0, 4.88), mat=glass)
        k.box(f"mulS{s}", (0.2, 0.14, 0.86), at=(s * 6.02, 0, 4.88), mat=trim)
    k.box("winB", (8.0, 0.12, 0.76), at=(0, -3.98, 4.88), mat=glass)
    for s in (-1, 1):
        k.box(f"mulB{s}", (0.14, 0.2, 0.86), at=(s * 1.35, -3.98, 4.88), mat=trim)

    # Big shutter door, recessed in its opening, with slats and a steel frame.
    k.box("shutter", (4.5, 0.16, 4.05), at=(-2.9, 3.86, 2.025), mat=teal, bevel=0.02)
    for i, z in enumerate((0.9, 2.0, 3.1)):
        k.box(f"slat{i}", (4.4, 0.08, 0.16), at=(-2.9, 3.96, z), mat=trim, bevel=0.01)
    k.box("shJL", (0.28, 0.3, 4.3), at=(-5.34, 4.0, 2.15), mat=trim, bevel=0.02)
    k.box("shJR", (0.28, 0.3, 4.3), at=(-0.46, 4.0, 2.15), mat=trim, bevel=0.02)
    k.box("shHead", (5.16, 0.3, 0.28), at=(-2.9, 4.0, 4.16), mat=trim, bevel=0.02)
    k.box("shHandle", (0.45, 0.12, 0.14), at=(-2.9, 3.99, 0.45), mat=trim, bevel=0.01)

    # Person door with a window, a bar handle and a steel frame.
    k.box("pdoor", (3.06, 0.14, 3.55), at=(3.0, 3.87, 1.775), mat=door, bevel=0.02)
    k.box("pwin", (1.7, 0.16, 0.6), at=(3.0, 3.9, 2.7), mat=glass)
    k.box("pHandle", (0.1, 0.12, 0.5), at=(4.15, 4.0, 1.6), mat=trim, bevel=0.01)
    k.box("pJL", (0.26, 0.3, 3.8), at=(1.37, 4.0, 1.9), mat=trim, bevel=0.02)
    k.box("pJR", (0.26, 0.3, 3.8), at=(4.63, 4.0, 1.9), mat=trim, bevel=0.02)
    k.box("pHead", (3.52, 0.3, 0.26), at=(3.0, 4.0, 3.63), mat=trim, bevel=0.02)
