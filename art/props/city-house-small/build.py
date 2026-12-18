"""Town house: the reference for the City homes and City shops groups.

A two-storey 1990s family house: mint render, a red clay-tile hip roof with
deep eaves, cream frames round recessed windows, a balcony over the entry.
Body 6.0 x 5.6 m on a concrete plinth, floors 3 m apart, front at +Y.
"""

W, D = 6.0, 5.6          # body width (x) and depth (y)
TOP = 6.0                # top of the walls
EAVE = 0.5               # roof overhang
PITCH_H = 1.6            # roof rise


def build(k):
    wall = k.mat("wall", k.WALL_MINT, "concrete", colour2="#a8d8bf", wear=0.3)
    trim = k.mat("trim", k.CREAM, "plastic", wear=0.3)
    roof = k.mat("roof", k.ROOF_RED, "rooftile", axis="X")
    roof_y = k.mat("roof_y", k.ROOF_RED, "rooftile", axis="Y")
    glass = k.mat("glass", k.GLASS, "plastic", rough=0.15)
    base = k.mat("base", k.CONCRETE, "concrete")
    unit = k.mat("unit", k.WHITE, "plastic", wear=0.2)
    dark = k.mat("dark", k.INK, "plastic")
    lamp = k.mat("lamp", k.CORE, "glow", glow=2)
    leaf = k.mat("leaf", k.GRASS, "grass")

    X, Y = W / 2, D / 2
    k.box("plinth", (W + 0.2, D + 0.2, 0.35), at=(0, 0, 0.175), mat=base, bevel=0.03)
    walls = k.box("walls", (W, D, TOP - 0.35), at=(0, 0, 0.35 + (TOP - 0.35) / 2), mat=wall, bevel=0.05)
    k.box("band", (W + 0.12, D + 0.12, 0.2), at=(0, 0, 3.2), mat=trim, bevel=0.03)
    k.box("fascia", (W + 0.1, D + 0.1, 0.25), at=(0, 0, TOP - 0.12), mat=trim, bevel=0.03)

    # face: (outward normal axis, sign). u runs along the wall, d is outward from the wall.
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

    # Front: the entry recess on the right, a window on the left, a balcony door above.
    k.cut(walls, k.box("entry_cut", (1.6, 1.2, 2.3), at=(1.6, Y, 0.35 + 1.15)))
    k.box("door_frame", (1.5, 0.1, 2.25), at=(1.6, Y - 0.55, 1.47), mat=trim, bevel=0.02)
    for s in (-1, 1):
        k.box(f"door_glass{s}", (0.62, 0.06, 1.95), at=(1.6 + s * 0.35, Y - 0.48, 1.5), mat=glass)
        for z in (0.95, 1.5, 2.05):
            k.box(f"door_bar{s}{z}", (0.62, 0.05, 0.05), at=(1.6 + s * 0.35, Y - 0.44, z), mat=trim)
    k.box("door_pull", (0.05, 0.06, 0.3), at=(1.32, Y - 0.4, 1.4), mat=dark)
    k.box("step", (1.8, 0.6, 0.2), at=(1.6, Y + 0.35, 0.1), mat=base, bevel=0.03)
    k.box("entry_lamp", (0.2, 0.12, 0.26), at=(0.55, Y + 0.06, 2.35), mat=lamp, bevel=0.03)
    window("fw1", "front", -1.4, 1.75, 1.8, 1.2)
    window("fw2", "front", -1.4, 4.6, 1.6, 1.2)
    window("fbd", "front", 1.6, 4.55, 1.5, 2.0)

    # The balcony over the entry: a slab, a solid lower panel and a chunky top rail.
    k.box("balcony", (2.6, 1.2, 0.18), at=(1.6, Y + 0.6, 3.4), mat=trim, bevel=0.03)
    k.box("bal_front", (2.6, 0.08, 0.55), at=(1.6, Y + 1.16, 3.77), mat=wall, bevel=0.02)
    k.box("bal_rail", (2.7, 0.12, 0.1), at=(1.6, Y + 1.16, 4.1), mat=trim, bevel=0.03)
    for s in (-1, 1):
        k.box(f"bal_side{s}", (0.08, 1.2, 0.55), at=(1.6 + s * 1.26, Y + 0.6, 3.77), mat=wall, bevel=0.02)
        k.box(f"bal_srail{s}", (0.12, 1.2, 0.1), at=(1.6 + s * 1.26, Y + 0.6, 4.1), mat=trim, bevel=0.03)
        k.box(f"bal_brace{s}", (0.12, 0.9, 0.12), at=(1.6 + s * 1.1, Y + 0.45, 3.05), rot=(30, 0, 0), mat=trim)

    # The other walls.
    window("rw1", "right", 0, 1.75, 1.6, 1.2)
    window("rw2", "right", 0, 4.6, 1.6, 1.2)
    window("lw1", "left", 1.0, 1.9, 0.9, 0.9, mullion=False)
    window("lw2", "left", -1.0, 4.6, 1.2, 1.2)
    window("bw1", "back", -1.5, 1.75, 2.0, 1.2)
    window("bw2", "back", -1.5, 4.6, 1.2, 1.2)
    window("bw3", "back", 1.5, 4.6, 1.2, 1.2)

    # Hip roof: two gable prisms intersected, so each slope keeps the tile
    # material whose channels run down it.
    rx, ry = X + EAVE, Y + EAVE
    ridge = k.prism("roof", [(-rx, 0), (rx, 0), (rx, 0.15), (0, 0.15 + PITCH_H), (-rx, 0.15)],
                    2 * ry, at=(0, 0, TOP), mat=roof_y)
    hy = 0.15 + PITCH_H * ry / rx
    other = k.prism("roof_b", [(-ry, 0), (ry, 0), (ry, 0.15), (0, hy), (-ry, 0.15)],
                    2 * rx, at=(0, 0, TOP), rot=(0, 0, 90), mat=roof)
    k.cut(ridge, other, op="INTERSECT")
    peak = TOP + hy
    k.box("ridge_cap", (2 * (rx - ry) + 0.5, 0.3, 0.16), at=(0, 0, peak - 0.02), mat=roof, bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.pipe(f"hip{sx}{sy}", [(sx * (rx - ry), 0, peak - 0.02), (sx * rx, sy * ry, TOP + 0.2)], 0.09, mat=roof)

    # Gutters round the eaves and downpipes at two corners.
    for s in (-1, 1):
        k.cyl(f"gutter_y{s}", 0.08, 2 * rx, at=(0, s * (ry + 0.04), TOP + 0.05), rot=(0, 90, 0), mat=trim, verts=12)
        k.cyl(f"gutter_x{s}", 0.08, 2 * ry, at=(s * (rx + 0.04), 0, TOP + 0.05), rot=(90, 0, 0), mat=trim, verts=12)
    for name, x, y in (("pipe_fl", -X - 0.08, Y - 0.15), ("pipe_br", X + 0.08, -Y + 0.15)):
        sy = 1 if y > 0 else -1
        k.pipe(name, [(x, sy * (ry + 0.04), TOP), (x, y, TOP - 0.4), (x, y, 0.35)], 0.06, mat=trim)

    # A vent stack through the roof, an air conditioner on the left wall, a shrub by the step.
    k.cyl("vent", 0.14, 1.2, at=(-1.4, -1.2, TOP + 1.0), mat=unit, verts=12)
    k.cyl("vent_cap", 0.22, 0.12, at=(-1.4, -1.2, TOP + 1.66), mat=dark, verts=12)
    k.box("ac", (0.38, 0.9, 0.65), at=(-X - 0.22, -1.3, 0.8), mat=unit, bevel=0.04)
    k.cyl("ac_fan", 0.24, 0.04, at=(-X - 0.42, -1.4, 0.8), rot=(0, 90, 0), mat=dark, verts=16)
    k.pipe("ac_pipe", [(-X - 0.1, -0.8, 1.0), (-X - 0.1, -0.8, 2.6)], 0.04, mat=unit)
    k.cyl("pot", 0.28, 0.4, at=(2.8, Y + 0.45, 0.2), mat=base, r2=0.22, verts=16)
    k.sphere("shrub", 0.4, at=(2.8, Y + 0.45, 0.65), mat=leaf, scale=(1, 1, 0.85))
