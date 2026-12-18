"""Apartment block: a four-storey 1990s danchi. Pale peach walls with cream
floor bands, an open walkway with a solid parapet along the front, a stair
tower at the left end, balconies with laundry rails at the back, a rooftop
water tank with railing, and air conditioner units. Closed building.
Body 13 x 6.6 m, floors 3 m apart, front at +Y, catalogue size 14 x 9 x 13.
"""


def build(k):
    wall = k.mat("wall", k.WALL_PEACH, "concrete", colour2="#f5b58f", wear=0.3)
    trim = k.mat("trim", k.CREAM, "plastic", wear=0.3)
    base = k.mat("base", k.CONCRETE, "concrete")
    glass = k.mat("glass", k.GLASS, "plastic", rough=0.15)
    unit = k.mat("unit", k.WHITE, "plastic", wear=0.2)
    dark = k.mat("dark", k.INK, "plastic")
    dmat = k.mat("door", k.TEAL, "plastic", wear=0.3)

    X, Y = 6.5, 3.3          # half width, front wall face
    TOP = 12.0               # top of the walls, four floors of 3 m
    TX = -5.4                # stair tower centre x (tower spans x -7.0..-3.8)

    walls = k.box("walls", (13, 6.6, TOP), at=(0, 0, TOP / 2), mat=wall, bevel=0.04)
    tower = k.box("tower", (3.2, 7.0, 12.9), at=(TX, -0.2, 6.45), mat=wall, bevel=0.04)

    # face: (outward normal axis, sign). u runs along the wall, d is outward from the wall.
    def place(face, u, d, z):
        if face == "front":
            return (u, Y + d, z)
        if face == "back":
            return (u, -Y - d, z)
        if face == "right":
            return (X + d, u, z)
        return (-7.0 - d, u, z)   # left face, on the tower

    def size(face, w, t, h):
        return (w, t, h) if face in ("front", "back") else (t, w, h)

    def door(name, face, u, z0, target, leaf=None, handle=True):
        """A door standing on the floor at z0. The cut reaches below the floor
        so no threshold strip is left across the doorway."""
        w, h = 1.1, 2.3
        c1 = k.box(name + "c1", size(face, w, 0.5, h + 0.05), at=place(face, u, 0, z0 + h / 2))
        k.cut(target, c1)
        fb = z0 - 0.02 if z0 else 0.0   # frame bottom, never below the ground
        fh = z0 + h + 0.11 - fb
        fr = k.box(name + "fr", size(face, w + 0.26, 0.14, fh),
                   at=place(face, u, 0, fb + fh / 2), mat=trim, bevel=0.01)
        c2 = k.box(name + "c2", size(face, w, 0.5, h + 0.05), at=place(face, u, 0, z0 + h / 2))
        k.cut(fr, c2)
        k.box(name + "lf", size(face, w - 0.08, 0.07, h - 0.12),
              at=place(face, u, -0.06, z0 + (h - 0.12) / 2), mat=leaf or dmat, bevel=0.01)
        if handle:
            k.box(name + "hd", size(face, 0.05, 0.08, 0.3),
                  at=place(face, u + w / 2 - 0.22, -0.04, z0 + 1.05), mat=dark)

    def window(name, face, u, z, w, h, target):
        """A recessed window: cut, a cream ring frame, glass set back."""
        c1 = k.box(name + "c1", size(face, w, 0.5, h), at=place(face, u, 0, z))
        k.cut(target, c1)
        fr = k.box(name + "fr", size(face, w + 0.24, 0.12, h + 0.24),
                   at=place(face, u, 0.01, z), mat=trim, bevel=0.01)
        c2 = k.box(name + "c2", size(face, w, 0.5, h), at=place(face, u, 0, z))
        k.cut(fr, c2)
        k.box(name + "gl", size(face, w - 0.04, 0.05, h - 0.04), at=place(face, u, -0.13, z), mat=glass)

    # Front: a row of three doors and two windows on every floor.
    for f in range(4):
        z0 = 3 * f if f else 0.0
        for i, x in enumerate((-2.7, -0.1, 2.5)):
            door(f"fd{f}{i}", "front", x, z0, walls)
        for i, x in enumerate((-1.4, 1.2)):
            window(f"fw{f}{i}", "front", x, 3 * f + 1.75, 1.3, 1.1, walls)

    # Stair tower: a door on the walkway side each floor, a small window on the left face.
    for f in range(4):
        z0 = 3 * f if f else 0.0
        door(f"td{f}", "front", TX, z0, tower)
        window(f"tw{f}", "left", -0.2, 3 * f + 1.8, 0.9, 0.9, tower)

    # Back: a glazed balcony door above the ground floor, windows elsewhere.
    for f in range(4):
        if f == 0:
            window("bws0", "back", 1.2, 1.75, 1.5, 1.2, walls)
        else:
            door(f"bd{f}", "back", 1.2, 3 * f, walls, leaf=glass, handle=False)
        window(f"bw{f}", "back", -2.6, 3 * f + 1.75, 1.2, 1.1, walls)
        if f:
            window(f"be{f}", "back", 4.8, 3 * f + 1.75, 1.2, 1.1, walls)

    # Right face: a window per floor.
    for f in range(4):
        window(f"rw{f}", "right", 0.4, 3 * f + 1.75, 1.2, 1.1, walls)

    # Air conditioner units on the right face, one per floor.
    for f in range(4):
        z = 3 * f + 1.0
        k.box(f"ac{f}", (0.34, 0.8, 0.58), at=(6.7, -1.6, z), mat=unit, bevel=0.02)
        k.cyl(f"acf{f}", 0.2, 0.04, at=(6.88, -1.6, z), rot=(0, 90, 0), mat=dark, verts=12)

    # The walkway along the front: a slab, a solid parapet and a cream cap on each floor.
    for f in range(4):
        zt = 0.18 if f == 0 else 3 * f
        k.box(f"walk{f}", (13.5, 1.8, 0.18), at=(-0.25, 4.2, zt - 0.09), mat=base, bevel=0.02)
        k.box(f"par{f}", (13.5, 0.14, 0.92), at=(-0.25, 5.03, zt + 0.46), mat=wall, bevel=0.02)
        k.box(f"parc{f}", (13.62, 0.26, 0.1), at=(-0.25, 5.03, zt + 0.97), mat=trim, bevel=0.01)
    for i, x in enumerate((-3.4, -0.9, 1.6, 4.1, 6.2)):
        k.box(f"col{i}", (0.16, 0.16, 9.0), at=(x, 4.94, 4.5), mat=trim, bevel=0.01)

    # Cream floor bands on the body and the tower, plus the top fascia and tower cap.
    for f in (1, 2, 3):
        k.box(f"band{f}", (13.14, 6.74, 0.26), at=(0, 0, 3 * f), mat=trim, bevel=0.02)
        k.box(f"tband{f}", (3.34, 7.14, 0.26), at=(TX, -0.2, 3 * f), mat=trim, bevel=0.02)
    k.box("fascia", (13.16, 6.76, 0.3), at=(0, 0, 11.95), mat=trim, bevel=0.02)
    k.box("tcap", (3.44, 7.24, 0.26), at=(TX, -0.2, 12.95), mat=trim, bevel=0.02)

    # Concrete skirting on the back and right faces, clear of every doorway.
    k.box("skirt_b", (13.1, 0.14, 0.35), at=(0, -3.37, 0.175), mat=base, bevel=0.01)
    k.box("skirt_r", (0.14, 6.6, 0.35), at=(6.57, 0, 0.175), mat=base, bevel=0.01)

    # Balconies with laundry rails at the back, on the three upper floors.
    for f in (1, 2, 3):
        zt = 3 * f
        k.box(f"balc{f}", (6.4, 1.3, 0.16), at=(1.2, -3.95, zt - 0.08), mat=base, bevel=0.02)
        k.box(f"balw{f}", (6.4, 0.12, 0.5), at=(1.2, -4.54, zt + 0.25), mat=wall, bevel=0.01)
        k.box(f"balr{f}", (6.52, 0.18, 0.09), at=(1.2, -4.54, zt + 0.54), mat=trim, bevel=0.01)
        for j, lz in enumerate((1.05, 1.5, 1.95)):
            k.pipe(f"rail{f}{j}", [(-1.9, -4.54, zt + lz), (4.3, -4.54, zt + lz)], 0.045, mat=unit, verts=8)
        for i, px in enumerate((-1.9, 4.3)):
            k.box(f"railp{f}{i}", (0.07, 0.07, 2.0), at=(px, -4.54, zt + 1.0), mat=unit)

    # Roof: a deck, a low parapet with cream caps, then a pipe railing on top.
    k.box("deck", (10.3, 6.6, 0.16), at=(1.35, 0, 12.08), mat=base, bevel=0.02)
    k.box("rp_f", (10.3, 0.16, 0.45), at=(1.35, 3.22, 12.38), mat=wall, bevel=0.01)
    k.box("rp_b", (10.3, 0.16, 0.45), at=(1.35, -3.22, 12.38), mat=wall, bevel=0.01)
    k.box("rp_l", (0.16, 6.28, 0.45), at=(-3.72, 0, 12.38), mat=wall, bevel=0.01)
    k.box("rp_r", (0.16, 6.28, 0.45), at=(6.42, 0, 12.38), mat=wall, bevel=0.01)
    k.box("rpc_f", (10.42, 0.28, 0.1), at=(1.35, 3.22, 12.65), mat=trim, bevel=0.01)
    k.box("rpc_b", (10.42, 0.28, 0.1), at=(1.35, -3.22, 12.65), mat=trim, bevel=0.01)
    k.box("rpc_l", (0.28, 6.56, 0.1), at=(-3.72, 0, 12.65), mat=trim, bevel=0.01)
    k.box("rpc_r", (0.28, 6.56, 0.1), at=(6.42, 0, 12.65), mat=trim, bevel=0.01)
    for i, x in enumerate((-3.4, -1.6, 0.2, 2.0, 3.8, 5.6)):
        k.box(f"rpf{i}", (0.07, 0.07, 0.62), at=(x, 3.22, 13.01), mat=trim)
        k.box(f"rpb{i}", (0.07, 0.07, 0.62), at=(x, -3.22, 13.01), mat=trim)
    for i, y in enumerate((-2.6, -0.87, 0.87, 2.6)):
        k.box(f"rpl{i}", (0.07, 0.07, 0.62), at=(-3.72, y, 13.01), mat=trim)
        k.box(f"rpr{i}", (0.07, 0.07, 0.62), at=(6.42, y, 13.01), mat=trim)
    for z in (12.98, 13.28):
        k.pipe(f"rrf{z}", [(-3.5, 3.22, z), (6.4, 3.22, z)], 0.045, mat=trim, verts=8)
        k.pipe(f"rrb{z}", [(-3.5, -3.22, z), (6.4, -3.22, z)], 0.045, mat=trim, verts=8)
        k.pipe(f"rrl{z}", [(-3.72, -3.14, z), (-3.72, 3.14, z)], 0.045, mat=trim, verts=8)
        k.pipe(f"rrr{z}", [(6.42, -3.14, z), (6.42, 3.14, z)], 0.045, mat=trim, verts=8)

    # Rooftop water tank on legs with a cap, and two vent stacks.
    for i, (lx, ly) in enumerate(((-0.42, -0.42), (0.42, -0.42), (-0.42, 0.42), (0.42, 0.42))):
        k.box(f"tankl{i}", (0.09, 0.09, 0.26), at=(4.4 + lx, -1.4 + ly, 12.29), mat=dark)
    k.lathe("tank", [(0, 0), (0.72, 0), (0.72, 0.6), (0.52, 0.78), (0, 0.84)],
            at=(4.4, -1.4, 12.42), mat=unit, verts=16)
    k.cyl("tankc", 0.15, 0.08, at=(4.4, -1.4, 13.3), mat=dark, verts=12)
    for i, (vx, vy) in enumerate(((-1.6, 1.6), (0.8, -2.0))):
        k.cyl(f"vent{i}", 0.11, 0.7, at=(vx, vy, 12.51), mat=unit, verts=12)
        k.cyl(f"ventc{i}", 0.17, 0.08, at=(vx, vy, 12.9), mat=dark, verts=12)

    # Downpipes at the front right corner and along the tower.
    k.pipe("pipe_fr", [(6.62, 3.42, 12.05), (6.62, 3.42, 0.2)], 0.06, mat=trim, verts=12)
    k.pipe("pipe_tl", [(-7.14, 3.0, 12.75), (-7.14, 3.0, 0.2)], 0.06, mat=trim, verts=12)
