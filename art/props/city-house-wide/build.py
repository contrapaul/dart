"""Corner house: a wider two storey L shaped corner house for the City homes group.

Pale sky blue render, a blue clay tile gable roof on the main block, a lower
wing with its own roof and a garage with a roller shutter, a porch over the
front door, a fenced balcony, sliding windows with flower boxes, gutters.
Overall about 10 x 8 m on a concrete plinth, front at +Y, closed building.
"""

TOP = 6.0               # top of the main walls
MX0, MX1 = -4.6, 2.0    # main block left and right
MY0, MY1 = -3.6, 3.4    # main block back and front
WX1 = 4.6               # wing right wall
WY1 = 2.6               # wing front wall


def build(k):
    wall = k.mat("wall", k.WALL_SKY, "concrete", colour2="#a3c9e4", wear=0.3)
    trim = k.mat("trim", k.CREAM, "plastic", wear=0.3)
    roof = k.mat("roof", k.ROOF_BLUE, "rooftile", axis="X")
    glass = k.mat("glass", k.GLASS, "plastic", rough=0.15)
    base = k.mat("base", k.CONCRETE, "concrete")
    unit = k.mat("unit", k.WHITE, "plastic", wear=0.2)
    dark = k.mat("dark", k.INK, "plastic")
    lamp = k.mat("lamp", k.CORE, "glow", glow=2)
    leaf = k.mat("leaf", k.GRASS, "grass")
    door_m = k.mat("door", k.TEAL, "painted")
    shutter = k.mat("shutter", k.STEEL_L, "painted", wear=0.3)
    fbox = k.mat("fbox", k.ROOF_TERRA, "plastic")

    # Plinths and the two wall blocks.
    k.box("plinth_main", (6.9, 7.2, 0.35), at=(-1.3, -0.1, 0.175), mat=base, bevel=0.03)
    k.box("plinth_wing", (2.9, 6.4, 0.35), at=(3.35, -0.5, 0.175), mat=base, bevel=0.03)
    walls = k.box("walls_main", (MX1 - MX0, MY1 - MY0, TOP - 0.35),
                  at=(-1.3, -0.1, 0.35 + (TOP - 0.35) / 2), mat=wall, bevel=0.05)
    wing = k.box("walls_wing", (WX1 - MX1, WY1 - MY0, 3.2 - 0.35),
                 at=((MX1 + WX1) / 2, (WY1 + MY0) / 2, 0.35 + (3.2 - 0.35) / 2), mat=wall, bevel=0.05)
    k.box("band", (6.72, 7.12, 0.2), at=(-1.3, -0.1, 3.3), mat=trim, bevel=0.03)
    k.box("fascia", (6.72, 7.12, 0.25), at=(-1.3, -0.1, TOP - 0.1), mat=trim, bevel=0.03)
    k.box("wing_fascia", (2.72, 6.32, 0.2), at=(3.35, -0.5, 3.12), mat=trim, bevel=0.03)

    # Face helpers: face is a wall plane, u runs along it, d is outward from it.
    def place(face, u, d, z):
        if face == "front":
            return (u, MY1 + d, z)
        if face == "back":
            return (u, MY0 - d, z)
        if face == "left":
            return (MX0 - d, u, z)
        if face == "right":
            return (MX1 + d, u, z)
        if face == "wfront":
            return (u, WY1 + d, z)
        return (WX1 + d, u, z)

    def size(face, w, t, h):
        return (w, t, h) if face in ("front", "back", "wfront") else (t, w, h)

    def window(name, target, face, u, z, w, h, mullion=True, flower=False):
        k.cut(target, k.box(f"{name}_cut", size(face, w, 0.5, h), at=place(face, u, 0, z)))
        k.box(f"{name}_glass", size(face, w - 0.04, 0.05, h - 0.04), at=place(face, u, -0.2, z), mat=glass)
        if mullion:
            k.box(f"{name}_mull", size(face, 0.08, 0.06, h), at=place(face, u, -0.16, z), mat=trim)
            k.box(f"{name}_track", size(face, w - 0.1, 0.05, 0.07), at=place(face, u, -0.16, z), mat=trim)
        k.box(f"{name}_head", size(face, w + 0.2, 0.12, 0.1), at=place(face, u, 0.04, z + h / 2 + 0.05), mat=trim, bevel=0.02)
        k.box(f"{name}_sill", size(face, w + 0.24, 0.24, 0.1), at=place(face, u, 0.08, z - h / 2 - 0.05), mat=trim, bevel=0.02)
        for s in (-1, 1):
            k.box(f"{name}_jamb{s}", size(face, 0.08, 0.1, h), at=place(face, u + s * (w / 2 + 0.04), 0.03, z), mat=trim)
        if flower:
            k.box(f"{name}_fbox", size(face, w + 0.2, 0.30, 0.22), at=place(face, u, 0.13, z - h / 2 - 0.27), mat=fbox, bevel=0.02)
            for s in (-1, 0, 1):
                k.sphere(f"{name}_plant{s}", 0.13, at=place(face, u + s * (w / 2 - 0.15), 0.16, z - h / 2 - 0.12), mat=leaf, segments=10)

    # Windows: front face first, then round the house. The two ground floor
    # front windows get flower boxes.
    window("fw1", walls, "front", -3.4, 1.85, 1.6, 1.2, flower=True)
    window("fw2", walls, "front", -1.3, 1.85, 1.4, 1.2, flower=True)
    window("fw3", walls, "front", -3.4, 4.6, 1.6, 1.2)
    window("fw4", walls, "front", -1.3, 4.6, 1.4, 1.2)
    window("fbd", walls, "front", 1.2, 4.45, 1.3, 2.0)
    window("rw1", walls, "right", 0.5, 4.8, 1.4, 1.1)
    window("lw1", walls, "left", 1.0, 1.85, 1.2, 1.0, mullion=False)
    window("lw2", walls, "left", -1.2, 4.6, 1.2, 1.2)
    window("bw1", walls, "back", -2.6, 1.85, 1.6, 1.2)
    window("bw2", walls, "back", 0.6, 4.6, 1.2, 1.2)
    window("bw3", walls, "back", -2.6, 4.6, 1.2, 1.2)
    window("gw1", wing, "wright", -1.6, 1.9, 1.0, 0.9, mullion=False)
    window("gw2", wing, "back", 3.3, 1.9, 1.0, 0.9, mullion=False)

    # Front door, recessed, with a small porch: slab, two posts, a gable roof.
    k.cut(walls, k.box("door_cut", (1.5, 1.0, 2.35), at=(1.2, MY1, 1.525)))
    k.box("door", (1.4, 0.08, 2.3), at=(1.2, 2.98, 1.5), mat=door_m, bevel=0.02)
    k.box("door_pull", (0.06, 0.07, 0.3), at=(0.68, 3.06, 1.5), mat=dark)
    k.box("door_head", (1.7, 0.14, 0.12), at=(1.2, MY1 + 0.04, 2.76), mat=trim, bevel=0.02)
    k.box("entry_lamp", (0.2, 0.12, 0.26), at=(0.1, MY1 + 0.06, 2.4), mat=lamp, bevel=0.03)
    k.box("porch_slab", (2.2, 0.95, 0.2), at=(1.2, 3.82, 0.1), mat=base, bevel=0.03)
    for s in (-1, 1):
        k.box(f"porch_post{s}", (0.14, 0.14, 2.6), at=(1.2 + s * 0.85, 4.18, 1.5), mat=trim, bevel=0.02)
    # A sloped awning over the porch, clear of the balcony slab above.
    k.box("porch_roof", (2.3, 1.0, 0.08), at=(1.2, 3.88, 2.88), rot=(-8, 0, 0), mat=roof, bevel=0.02)

    # The fenced balcony over the porch: slab, top rails and chunky balusters.
    k.box("balcony", (2.4, 1.15, 0.16), at=(1.2, 3.98, 3.35), mat=trim, bevel=0.03)
    k.box("bal_rail", (2.5, 0.1, 0.1), at=(1.2, 4.5, 4.25), mat=trim, bevel=0.03)
    for i, x in enumerate((0.1, 0.65, 1.2, 1.75, 2.3)):
        k.box(f"bal_post{i}", (0.08, 0.08, 0.82), at=(x, 4.5, 3.84), mat=trim)
    for s in (-1, 1):
        k.box(f"bal_side{s}", (0.1, 1.15, 0.1), at=(1.2 + s * 1.15, 3.98, 4.25), mat=trim, bevel=0.03)
        k.box(f"bal_sidepost{s}", (0.08, 0.08, 0.82), at=(1.2 + s * 1.15, 3.98, 3.84), mat=trim)

    # The garage in the wing: a recessed opening, a ribbed roller shutter,
    # guide rails and a hood. The shutter stands closed, the house is sealed.
    k.cut(wing, k.box("garage_cut", (2.3, 1.0, 2.35), at=(3.3, WY1, 1.525)))
    k.box("shutter", (2.2, 0.08, 2.3), at=(3.3, 2.38, 1.5), mat=shutter, bevel=0.02)
    for i, z in enumerate((0.6, 1.05, 1.5, 1.95, 2.4)):
        k.box(f"slat{i}", (2.2, 0.05, 0.07), at=(3.3, 2.32, z), mat=dark)
    k.box("shutter_hood", (2.5, 0.35, 0.22), at=(3.3, 2.72, 2.85), mat=trim, bevel=0.03)
    for s in (-1, 1):
        k.box(f"shutter_rail{s}", (0.12, 0.14, 2.4), at=(3.3 + s * 1.17, 2.55, 1.55), mat=trim)

    # Roofs: the main gable runs along X, the wing gets its own lower gable.
    k.prism("roof", [(-4.0, 0), (4.0, 0), (4.0, 0.15), (0, 1.4), (-4.0, 0.15)], 7.6,
            at=(-1.3, -0.1, TOP), rot=(0, 0, 90), mat=roof)
    k.box("ridge_cap", (8.0, 0.32, 0.16), at=(-1.3, -0.1, 7.38), mat=roof, bevel=0.04)
    k.prism("wing_roof", [(-3.5, 0), (3.5, 0), (3.5, 0.12), (0, 1.0), (-3.5, 0.12)], 3.1,
            at=(3.45, -0.5, 3.2), rot=(0, 0, 90), mat=roof)
    k.box("wing_ridge_cap", (3.3, 0.28, 0.14), at=(3.45, -0.5, 4.16), mat=roof, bevel=0.03)

    # Gutters at the eaves and two downpipes.
    k.cyl("gutter_front", 0.08, 7.6, at=(-1.3, 3.94, 5.96), rot=(0, 90, 0), mat=trim, verts=12)
    k.cyl("gutter_back", 0.08, 7.6, at=(-1.3, -4.14, 5.96), rot=(0, 90, 0), mat=trim, verts=12)
    k.cyl("gutter_wing", 0.07, 3.1, at=(3.45, 3.04, 3.18), rot=(0, 90, 0), mat=trim, verts=12)
    k.pipe("pipe_fl", [(-4.4, 3.94, 5.9), (-4.4, 3.46, 5.4), (-4.4, 3.46, 0.45)], 0.06, mat=trim)
    k.pipe("pipe_br", [(2.1, -4.14, 5.9), (2.1, -3.66, 5.4), (2.1, -3.66, 0.45)], 0.06, mat=trim)

    # An air conditioner on the back wall and a vent stack through the roof.
    k.box("ac", (0.9, 0.4, 0.65), at=(1.2, -3.80, 0.95), mat=unit, bevel=0.04)
    k.cyl("ac_fan", 0.22, 0.05, at=(1.2, -4.02, 0.95), rot=(90, 0, 0), mat=dark, verts=16)
    k.pipe("ac_pipe", [(1.55, -3.64, 1.2), (1.55, -3.64, 3.0)], 0.04, mat=unit)
    k.cyl("vent", 0.14, 1.3, at=(-3.2, -1.6, 6.7), mat=unit, verts=12)
    k.cyl("vent_cap", 0.22, 0.12, at=(-3.2, -1.6, 7.42), mat=dark, verts=12)