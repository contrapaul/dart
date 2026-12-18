"""Shop house: a narrow two-storey 1990s shop house for the City shops group.

Ground floor: a large lit shop opening with a roller shutter half up, a
fabric awning just above it, display shelves of colourful boxes inside and
a low counter. A blank signboard with plain shapes over the awning.
Upstairs: a home with a recessed window and an air conditioner. Green
clay-tile hip roof, peach render, cream trim.
Body 5.0 x 6.0 m, walls to 5.6 m, front at +Y.
"""

W, D = 5.0, 6.0          # body width (x) and depth (y)
TOP = 5.6                # top of the walls
EAVE = 0.5               # roof overhang
PITCH_H = 1.5            # roof rise
OPEN_W, OPEN_H = 4.6, 2.6   # shop opening
REAR_Y = 0.8             # back of the shop recess (front wall face is y 3.0)


def build(k):
    wall = k.mat("wall", k.WALL_PEACH, "concrete", colour2="#f5b995", wear=0.3)
    trim = k.mat("trim", k.CREAM, "plastic", wear=0.3)
    roof = k.mat("roof", k.ROOF_GREEN, "rooftile", axis="X")
    roof_y = k.mat("roof_y", k.ROOF_GREEN, "rooftile", axis="Y")
    glass = k.mat("glass", k.GLASS, "plastic", rough=0.15)
    base = k.mat("base", k.CONCRETE, "concrete")
    unit = k.mat("unit", k.WHITE, "plastic", wear=0.2)
    dark = k.mat("dark", k.INK, "plastic")
    glow = k.mat("glow", k.CREAM, "glow", glow=1)
    wood = k.mat("wood", k.WOOD, "wood", axis="X")
    awn = k.mat("awn", k.ORANGE, "stripes", colour2=k.CREAM)
    shut = k.mat("shut", k.STEEL, "metal")
    box_o = k.mat("box_o", k.ORANGE, "plastic")
    box_t = k.mat("box_t", k.TEAL, "plastic")
    box_l = k.mat("box_l", k.LIME, "plastic")
    box_p = k.mat("box_p", k.PURPLE, "plastic")

    X, Y = W / 2, D / 2
    plinth = k.box("plinth", (W + 0.2, D + 0.2, 0.3), at=(0, 0, 0.15), mat=base, bevel=0.03)
    walls = k.box("walls", (W, D, TOP - 0.3), at=(0, 0, 0.3 + (TOP - 0.3) / 2), mat=wall, bevel=0.05)
    k.box("band", (W + 0.12, D + 0.12, 0.2), at=(0, 0, 3.15), mat=trim, bevel=0.03)
    k.box("fascia", (W + 0.1, D + 0.1, 0.25), at=(0, 0, TOP - 0.125), mat=trim, bevel=0.03)

    def place(face, u, d, z):
        if face == "front":
            return (u, Y + d, z)
        if face == "back":
            return (-u, -Y - d, z)
        if face == "right":
            return (X + d, -u, z)
        return (-X - d, u, z)

    def size(face, w, t, h):
        return (w, t, h) if face in ("front", "back") else (t, w, h)

    def window(name, face, u, z, w, h, mullion=True):
        cutter = k.box(f"{name}_cut", size(face, w, 0.5, h), at=place(face, u, 0, z))
        k.cut(walls, cutter)
        k.box(f"{name}_glass", size(face, w - 0.04, 0.05, h - 0.04), at=place(face, u, -0.2, z), mat=glass)
        if mullion:
            k.box(f"{name}_mull", size(face, 0.08, 0.06, h), at=place(face, u, -0.16, z), mat=trim)
        k.box(f"{name}_head", size(face, w + 0.2, 0.12, 0.1), at=place(face, u, 0.04, z + h / 2 + 0.05), mat=trim, bevel=0.02)
        k.box(f"{name}_sill", size(face, w + 0.24, 0.24, 0.1), at=place(face, u, 0.08, z - h / 2 - 0.05), mat=trim, bevel=0.02)
        for s in (-1, 1):
            k.box(f"{name}_jamb{s}", size(face, 0.08, 0.1, h), at=place(face, u + s * (w / 2 + 0.04), 0.03, z), mat=trim)

    # The shop opening: 4.6 wide, 2.6 tall, cut 2.2 m deep through wall and
    # plinth so the floor stays clear. Lined with a lit back and ceiling.
    cut_at = (0, (REAR_Y + 3.4) / 2, OPEN_H / 2)
    k.cut(walls, k.box("shop_cut", (OPEN_W, 2.6, OPEN_H), at=cut_at))
    k.cut(plinth, k.box("plinth_cut", (OPEN_W, 2.6, OPEN_H), at=cut_at))
    k.box("shop_floor", (OPEN_W, 2.2, 0.3), at=(0, 1.9, 0.15), mat=base, bevel=0.02)
    k.box("shop_back", (OPEN_W, 0.06, OPEN_H), at=(0, REAR_Y + 0.03, OPEN_H / 2), mat=glow)
    k.box("shop_ceil", (OPEN_W, 2.2, 0.06), at=(0, 1.9, OPEN_H - 0.03), mat=glow)
    for s in (-1, 1):
        k.box(f"shop_side{s}", (0.06, 2.2, OPEN_H), at=(s * (OPEN_W / 2 - 0.03), 1.9, OPEN_H / 2), mat=wood)

    # Two rows of display shelves, 1.6 m tall with 3 shelf levels: one along
    # the back, one along the left side. Loaded with small coloured boxes.
    cols = (box_o, box_l, box_t, box_p)
    shelf_z = (0.62, 1.1, 1.58)

    def shelf_run(name, cx, cy, w, along):
        # along: "x" for a run facing front, "y" for a run facing right
        for e in (-1, 1):
            if along == "x":
                at = (cx + e * (w / 2 - 0.04), cy, 1.1)
                post = (0.08, 0.35, 1.6)
            else:
                at = (cx, cy + e * (w / 2 - 0.04), 1.1)
                post = (0.35, 0.08, 1.6)
            k.box(f"{name}_post{e}", post, at=at, mat=trim, bevel=0.02)
        for z in shelf_z:
            board = (w, 0.35, 0.06) if along == "x" else (0.35, w, 0.06)
            k.box(f"{name}_board{z}", board, at=(cx, cy, z), mat=trim, bevel=0.01)
        i = 0
        for z in (0.8, 1.28):
            n = 5 if along == "x" else 2
            span = w - 0.5
            for j in range(n):
                off = -span / 2 + j * span / max(n - 1, 1)
                if along == "x":
                    at = (cx + off, cy, z)
                    b = (0.34, 0.3, 0.3)
                else:
                    at = (cx, cy + off, z)
                    b = (0.3, 0.34, 0.3)
                k.box(f"{name}_goods{i}", b, at=at, mat=cols[i % 4], bevel=0.02)
                i += 1

    shelf_run("back", -0.7, 1.06, 3.0, "x")
    shelf_run("side", -2.08, 2.0, 1.4, "y")

    # A low counter at the right of the opening with a small box on it.
    k.box("counter", (1.3, 0.6, 0.75), at=(1.5, 2.3, 0.675), mat=wood, bevel=0.02)
    k.box("counter_top", (1.4, 0.7, 0.06), at=(1.5, 2.3, 1.08), mat=trim, bevel=0.02)
    k.box("counter_box", (0.32, 0.28, 0.26), at=(1.5, 2.3, 1.24), mat=box_o, bevel=0.02)

    # The roller shutter, half up: a housing over the opening, guide rails
    # at the sides and slats covering only the top half.
    k.box("shutter_box", (4.9, 0.32, 0.3), at=(0, 3.06, 2.75), mat=unit, bevel=0.03)
    for s in (-1, 1):
        k.box(f"shutter_rail{s}", (0.12, 0.14, 2.6), at=(s * 2.36, 2.97, 1.3), mat=unit, bevel=0.02)
    for j, z in enumerate((2.45, 2.22, 1.99, 1.76, 1.53)):
        k.box(f"slat{j}", (4.5, 0.07, 0.21), at=(0, 2.96, z), mat=shut, bevel=0.01)
    k.box("shutter_bar", (4.5, 0.1, 0.1), at=(0, 2.96, 1.42), mat=shut, bevel=0.01)
    k.box("step", (4.4, 0.5, 0.15), at=(0, 3.3, 0.075), mat=base, bevel=0.02)

    # The awning just above the shutter: striped fabric sloping down to the
    # front, a valance at the edge and two support arms.
    k.box("awning", (4.8, 1.08, 0.07), at=(0, 3.45, 2.90), rot=(-22.8, 0, 0), mat=awn)
    k.box("awning_valance", (4.8, 0.06, 0.22), at=(0, 3.94, 2.62), mat=awn)
    for s in (-1, 1):
        k.pipe(f"awning_arm{s}", [(s * 2.1, 3.04, 2.35), (s * 2.1, 3.82, 2.78)], 0.04, mat=dark)

    # The signboard over the awning: a blank cream board with plain shapes.
    k.box("sign", (4.4, 0.14, 0.72), at=(0, 3.07, 3.96), mat=trim, bevel=0.03)
    k.cyl("sign_disc", 0.26, 0.06, at=(-1.5, 3.17, 3.96), rot=(90, 0, 0), mat=box_o, verts=16)
    k.prism("sign_tri", [(-0.3, 0), (0.3, 0), (0, 0.5)], 0.06, at=(0, 3.17, 3.72), mat=box_t)
    k.torus("sign_ring", 0.21, 0.055, at=(1.5, 3.17, 3.96), rot=(90, 0, 0), mat=box_l)

    # Upstairs: the front window, then the other walls.
    window("fw", "front", 0, 4.9, 1.8, 0.9)
    window("rw1", "right", -1.0, 1.7, 1.2, 1.0)
    window("rw2", "right", -1.0, 4.6, 1.2, 0.9)
    window("lw1", "left", 0.8, 1.7, 0.9, 0.9, mullion=False)
    window("lw2", "left", -0.6, 4.6, 1.2, 0.9)
    window("bw1", "back", -1.2, 1.7, 1.6, 1.0)
    window("bw2", "back", 1.2, 4.6, 1.2, 0.9)

    # Hip roof: two gable prisms intersected, the ridge along Y.
    rx, ry = X + EAVE, Y + EAVE
    hy = 0.15 + PITCH_H * rx / ry
    ridge = k.prism("roof", [(-rx, 0), (rx, 0), (rx, 0.15), (0, hy), (-rx, 0.15)],
                    2 * ry, at=(0, 0, TOP), mat=roof_y)
    other = k.prism("roof_b", [(-ry, 0), (ry, 0), (ry, 0.15), (0, 0.15 + PITCH_H), (-ry, 0.15)],
                    2 * rx, at=(0, 0, TOP), rot=(0, 0, 90), mat=roof)
    k.cut(ridge, other, op="INTERSECT")
    peak = TOP + hy
    k.box("ridge_cap", (0.3, 2 * (ry - rx) + 0.5, 0.16), at=(0, 0, peak - 0.02), mat=roof, bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.pipe(f"hip{sx}{sy}", [(0, sy * (ry - rx), peak - 0.02), (sx * rx, sy * ry, TOP + 0.2)], 0.09, mat=roof)

    # Gutters round the eaves and downpipes at the two front corners.
    for s in (-1, 1):
        k.cyl(f"gutter_y{s}", 0.08, 2 * rx, at=(0, s * (ry + 0.04), TOP + 0.05), rot=(0, 90, 0), mat=trim, verts=12)
        k.cyl(f"gutter_x{s}", 0.08, 2 * ry, at=(s * (rx + 0.04), 0, TOP + 0.05), rot=(90, 0, 0), mat=trim, verts=12)
    for name, x in (("pipe_fl", -X - 0.08), ("pipe_fr", X + 0.08)):
        k.pipe(name, [(x, ry + 0.04, TOP), (x, Y - 0.15, TOP - 0.4), (x, Y - 0.15, 0.3)], 0.06, mat=trim)

    # A vent stack through the roof and an air conditioner on the right wall.
    k.cyl("vent", 0.14, 1.0, at=(-1.2, -1.0, TOP + 0.9), mat=unit, verts=12)
    k.cyl("vent_cap", 0.22, 0.12, at=(-1.2, -1.0, TOP + 1.46), mat=dark, verts=12)
    k.box("ac", (0.38, 0.9, 0.65), at=(2.69, -0.8, 4.4), mat=unit, bevel=0.04)
    k.cyl("ac_fan", 0.24, 0.04, at=(2.9, -0.9, 4.4), rot=(0, 90, 0), mat=dark, verts=16)
    k.pipe("ac_pipe", [(2.62, -0.4, 4.05), (2.62, -0.4, 3.4)], 0.04, mat=unit)
