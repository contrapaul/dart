"""Row houses: three narrow two-storey town houses side by side.

Each unit is 4.0 m wide in its own pastel (mint, lilac, cream) with a
front-facing gable roof in its own clay-tile colour, a recessed front
door, an upstairs window with a little balcony and a potted plant, and
a ground floor window. The roofline steps between the houses. Body on a
concrete plinth, front at +Y, closed shell. 12.0 x about 7.0 x about 7.0 m.
"""

HW = 4.0               # width of one house
Y = 2.8                # front and back wall faces
EAVE = 0.55            # roof overhang front and back
ROOF_D = 2 * (Y + EAVE)  # roof depth, 6.7 m

# tag, x centre, wall colour, wall shade, roof colour, wall top, roof rise, door colour
HOUSES = [
    ("a", -4.0, "#bfe8d2", "#a8d8bf", "#d6474d", 5.1, 1.6, "#2bb8a6"),
    ("b", 0.0, "#dccbf2", "#c4b0de", "#c4683f", 5.4, 1.5, "#e8414f"),
    ("c", 4.0, "#f6ead2", "#e6d7b8", "#3e6fc2", 5.1, 1.6, "#3f9b6c"),
]


def build(k):
    trim = k.mat("trim", k.CREAM, "plastic", wear=0.3)
    glass = k.mat("glass", k.GLASS, "plastic", rough=0.15)
    base = k.mat("base", k.CONCRETE, "concrete")
    dark = k.mat("dark", k.INK, "plastic")
    leaf = k.mat("leaf", k.GRASS, "grass")
    outer = {}

    for tag, hx, wc, wc2, rc, top, pitch, dc in HOUSES:
        wall = k.mat(f"wall_{tag}", wc, "concrete", colour2=wc2, wear=0.3)
        roof = k.mat(f"roof_{tag}", rc, "rooftile", axis="X")
        door = k.mat(f"door_{tag}", dc, "plastic", wear=0.2)
        dx = hx - 1.0          # door side of the front
        wx = hx + 1.0          # window side of the front

        # Body: plinth, walls, floor band, top fascia.
        plinth = k.box(f"{tag}_plinth", (HW, 2 * Y + 0.2, 0.35), at=(hx, 0, 0.175), mat=base, bevel=0.03)
        walls = k.box(f"{tag}_walls", (HW, 2 * Y, top - 0.35), at=(hx, 0, 0.35 + (top - 0.35) / 2), mat=wall, bevel=0.05)
        k.box(f"{tag}_band", (HW, 2 * Y + 0.12, 0.18), at=(hx, 0, 3.25), mat=trim, bevel=0.03)
        k.box(f"{tag}_fascia", (HW, 2 * Y + 0.12, 0.22), at=(hx, 0, top - 0.11), mat=trim, bevel=0.03)

        # Gable roof: ridge runs front to back, so each unit keeps its own slope.
        k.prism(f"{tag}_roof", [(-HW / 2, 0), (HW / 2, 0), (0, pitch)], ROOF_D,
                at=(hx, 0, top), mat=roof, bevel=0.03)
        k.box(f"{tag}_ridge", (0.3, ROOF_D, 0.16), at=(hx, 0, top + pitch), mat=roof, bevel=0.04)
        k.cyl(f"{tag}_gutter", 0.07, HW, at=(hx, Y + EAVE + 0.05, top + 0.02), rot=(0, 90, 0), mat=trim, verts=12)

        # Front door, recessed into the wall and the plinth so the threshold stays clear.
        k.cut(walls, k.box(f"{tag}_door_cut", (1.1, 0.7, 2.7), at=(dx, Y, 1.15)))
        k.cut(plinth, k.box(f"{tag}_plinth_cut", (1.1, 0.7, 2.7), at=(dx, Y, 1.15)))
        k.box(f"{tag}_door_frame", (1.05, 0.12, 2.45), at=(dx, 2.6, 1.25), mat=trim, bevel=0.02)
        k.box(f"{tag}_door", (0.85, 0.08, 2.0), at=(dx, 2.68, 1.1), mat=door, bevel=0.02)
        k.box(f"{tag}_handle", (0.05, 0.06, 0.28), at=(dx + 0.32, 2.74, 1.15), mat=dark)
        k.box(f"{tag}_step", (1.5, 0.55, 0.2), at=(dx, 3.05, 0.1), mat=base, bevel=0.03)

        # Upstairs window with a little balcony and a potted plant.
        k.cut(walls, k.box(f"{tag}_uw_cut", (1.3, 0.6, 1.3), at=(wx, Y, 4.25)))
        k.box(f"{tag}_uw_glass", (1.26, 0.05, 1.26), at=(wx, 2.6, 4.25), mat=glass)
        k.box(f"{tag}_uw_mull", (0.07, 0.06, 1.3), at=(wx, 2.66, 4.25), mat=trim)
        k.box(f"{tag}_uw_head", (1.5, 0.12, 0.1), at=(wx, 2.84, 4.95), mat=trim, bevel=0.02)
        k.box(f"{tag}_uw_sill", (1.55, 0.22, 0.1), at=(wx, 2.88, 3.55), mat=trim, bevel=0.02)
        for s in (-1, 1):
            k.box(f"{tag}_uw_jamb{s}", (0.08, 0.1, 1.3), at=(wx + s * 0.69, 2.83, 4.25), mat=trim)
        k.box(f"{tag}_bal", (1.9, 0.75, 0.14), at=(wx, 3.175, 3.5), mat=trim, bevel=0.03)
        k.box(f"{tag}_bal_front", (1.9, 0.08, 0.5), at=(wx, 3.51, 3.82), mat=wall, bevel=0.02)
        k.box(f"{tag}_bal_rail", (2.0, 0.12, 0.1), at=(wx, 3.51, 4.12), mat=trim, bevel=0.03)
        for s in (-1, 1):
            k.box(f"{tag}_bal_side{s}", (0.08, 0.75, 0.5), at=(wx + s * 0.91, 3.175, 3.82), mat=wall, bevel=0.02)
        k.cyl(f"{tag}_pot", 0.16, 0.28, at=(wx + 0.55, 3.2, 3.71), mat=base, r2=0.13, verts=12)
        k.sphere(f"{tag}_shrub", 0.22, at=(wx + 0.55, 3.2, 4.0), mat=leaf, scale=(1, 1, 0.85))

        # Ground floor window on the front.
        k.cut(walls, k.box(f"{tag}_gw_cut", (1.4, 0.6, 1.2), at=(wx, Y, 1.9)))
        k.box(f"{tag}_gw_glass", (1.36, 0.05, 1.16), at=(wx, 2.6, 1.9), mat=glass)
        k.box(f"{tag}_gw_head", (1.6, 0.12, 0.1), at=(wx, 2.84, 2.55), mat=trim, bevel=0.02)
        k.box(f"{tag}_gw_sill", (1.6, 0.22, 0.1), at=(wx, 2.88, 1.25), mat=trim, bevel=0.02)

        # Back: one window on each floor.
        for nm, z in (("bwu", 4.25), ("bwl", 1.9)):
            k.cut(walls, k.box(f"{tag}_{nm}_cut", (1.3, 0.6, 1.2), at=(hx, -Y, z)))
            k.box(f"{tag}_{nm}_glass", (1.26, 0.05, 1.16), at=(hx, -2.6, z), mat=glass)
            k.box(f"{tag}_{nm}_sill", (1.5, 0.22, 0.1), at=(hx, -2.88, z - 0.7), mat=trim, bevel=0.02)

        if tag in ("a", "c"):
            outer[tag] = (walls, top, -1 if tag == "a" else 1)

    # The two outer walls get a small window and a downpipe each.
    for tag, (walls, top, side) in outer.items():
        hx = -4.0 if tag == "a" else 4.0
        ex = side * 6.0
        k.cut(walls, k.box(f"{tag}_sw_cut", (0.6, 1.1, 1.0), at=(ex, 0.6, 4.2)))
        k.box(f"{tag}_sw_glass", (0.05, 1.06, 0.96), at=(ex - side * 0.2, 0.6, 4.2), mat=glass)
        k.box(f"{tag}_sw_head", (0.12, 1.3, 0.1), at=(ex + side * 0.04, 0.6, 4.75), mat=trim, bevel=0.02)
        k.box(f"{tag}_sw_sill", (0.22, 1.3, 0.1), at=(ex + side * 0.04, 0.6, 3.65), mat=trim, bevel=0.02)
        k.pipe(f"{tag}_pipe", [(ex + side * 0.04, 2.6, top + 0.06), (ex + side * 0.04, 2.6, 0.4)], 0.06, mat=trim)
