"""Corner store: a one-storey 1990s corner convenience store.

Flat roof with a parapet, a long glowing glass front with a sliding door,
a purple band with glowing cream dots along the top front, roof units,
bins and a phone box, a side door on the left wall, AC units and crates
on the back. Body 8.4 x 7.4 m on a 9 x 8 plinth, front at +Y, height 5 m.
"""

W, D = 8.4, 7.4          # body width (x) and depth (y)
WALL_TOP = 4.4           # top of the walls
PLINTH_H = 0.3
FY = 3.4                 # front wall surface (body y -4.0 .. 3.4)


def build(k):
    wall = k.mat("wall", k.WALL_PEACH, "concrete", colour2="#f0b898", wear=0.3)
    trim = k.mat("trim", k.CREAM, "plastic", wear=0.3)
    base = k.mat("base", k.CONCRETE, "concrete")
    glass = k.mat("glass", k.GLASS, "plastic", rough=0.15)
    dark = k.mat("dark", k.INK, "plastic")
    glow = k.mat("glow", k.CREAM, "glow", glow=1)
    dots = k.mat("dots", k.CREAM, "glow", glow=2)
    shelf = k.mat("shelf", k.TEAL_D, "plastic", wear=0.3)
    goods = [k.mat("goodsA", k.ORANGE, "plastic"), k.mat("goodsB", k.LIME, "plastic"),
             k.mat("goodsC", k.TEAL, "plastic"), k.mat("goodsD", k.PURPLE, "plastic")]
    roof = k.mat("roof", k.CONCRETE_L, "concrete")

    k.box("plinth", (9.0, 8.0, PLINTH_H), at=(0, 0, PLINTH_H / 2), mat=base, bevel=0.03)
    walls = k.box("walls", (W, D, WALL_TOP - PLINTH_H), at=(0, -0.3, PLINTH_H + (WALL_TOP - PLINTH_H) / 2), mat=wall, bevel=0.05)

    # The long shop window: cut a wide opening with mullions.
    gw, gz0, gz1 = 5.6, 0.6, 2.9
    k.cut(walls, k.box("front_cut", (gw, 1.2, gz1 - gz0), at=(-1.1, 3.2, (gz0 + gz1) / 2)))
    # No glass pane: glass is opaque in the game, and the lit shelves must show.
    for i in range(1, 6):
        x = -1.1 - gw / 2 + i * gw / 6
        k.box(f"mull{i}", (0.09, 0.1, gz1 - gz0), at=(x, FY - 0.2, (gz0 + gz1) / 2), mat=trim)
    k.box("front_head", (gw + 0.24, 0.16, 0.14), at=(-1.1, FY + 0.02, gz1 + 0.07), mat=trim, bevel=0.02)
    k.box("front_sill", (gw + 0.24, 0.24, 0.12), at=(-1.1, FY - 0.02, gz0 - 0.06), mat=trim, bevel=0.02)

    # Lit interior: a cream glow panel 0.3 m behind the glass, three shelf rows
    # of goods boxes (orange, lime, teal, purple) in front of the glow.
    k.box("inner_glow", (gw, 0.06, gz1 - gz0), at=(-1.1, 2.87, (gz0 + gz1) / 2), mat=glow)
    for i, z in enumerate((0.95, 1.5, 2.05)):
        k.box(f"shelf{i}", (gw - 0.3, 0.2, 0.09), at=(-1.1, 3.0, z), mat=shelf, bevel=0.02)
        for j in range(8):
            x = -1.1 - (gw - 0.9) / 2 + j * (gw - 0.9) / 7
            k.box(f"goods{i}{j}", (0.46, 0.16, 0.28), at=(x, 3.0, z + 0.185), mat=goods[(i + j) % 4])

    # Flat roof and parapet.
    k.box("roof_slab", (W, D, 0.15), at=(0, -0.3, WALL_TOP + 0.075), mat=roof, bevel=0.02)
    pt = 0.15
    k.box("par_f", (W, pt, 0.45), at=(0, -0.3 + D / 2 - pt / 2, WALL_TOP + 0.15 + 0.225), mat=trim, bevel=0.02)
    k.box("par_b", (W, pt, 0.45), at=(0, -0.3 - D / 2 + pt / 2, WALL_TOP + 0.15 + 0.225), mat=trim, bevel=0.02)
    for s in (-1, 1):
        k.box(f"par_s{s}", (pt, D - 2 * pt, 0.45), at=(s * (W / 2 - pt / 2), -0.3, WALL_TOP + 0.375), mat=trim, bevel=0.02)

    # Roof units: two AC boxes with fan drums and a tank, all under the parapet line.
    unit = k.mat("unit", k.WHITE, "plastic", wear=0.2)
    for i, (ux, uy) in enumerate(((-2.4, -1.6), (1.6, -2.2))):
        k.box(f"ac{i}", (1.1, 0.85, 0.4), at=(ux, uy, 4.75), mat=unit, bevel=0.03)
        k.cyl(f"fan{i}", 0.28, 0.12, at=(ux, uy, 5.0 - 0.06), mat=dark, verts=16)
    k.cyl("tank", 0.42, 0.3, at=(3.1, 0.8, 4.82), mat=unit, verts=16, bevel=0.02)
    k.box("tank_base", (1.0, 1.0, 0.12), at=(3.1, 0.8, 4.61), mat=base, bevel=0.02)

    # Bins and a phone box shape by the door, on the plinth strip in front.
    pb = k.mat("phonebox", k.TEAL, "painted", wear=0.2)
    k.box("bin", (0.45, 0.45, 0.7), at=(1.55, 3.75, 0.65), mat=dark, bevel=0.03)
    k.box("bin_lid", (0.5, 0.5, 0.08), at=(1.55, 3.75, 1.04), mat=dark, bevel=0.02)
    k.box("phone_frame", (0.7, 0.55, 2.1), at=(3.9, 3.7, 1.35), mat=pb, bevel=0.03)
    k.box("phone_glass", (0.5, 0.06, 1.5), at=(3.9, 3.96, 1.45), mat=glass)
    k.box("phone_cap", (0.8, 0.6, 0.1), at=(3.9, 3.7, 2.45), mat=pb, bevel=0.02)
    k.box("phone_lamp", (0.16, 0.16, 0.1), at=(3.9, 3.7, 2.55), mat=glow, bevel=0.02)

    # A purple band with a row of glowing cream dots and a thin teal line,
    # in place of a sign.
    band = k.mat("band", k.PURPLE, "plastic")
    line = k.mat("bandline", k.TEAL, "plastic")
    k.box("band", (W + 0.06, 0.12, 0.6), at=(0, FY + 0.04, 3.52), mat=band, bevel=0.02)
    for i in range(6):
        k.cyl(f"dot{i}", 0.18, 0.06, at=(-3.5 + i * 1.4, FY + 0.13, 3.52), rot=(90, 0, 0), mat=dots, verts=16)
    k.box("band_line", (W + 0.06, 0.1, 0.08), at=(0, FY + 0.03, 3.18), mat=line, bevel=0.01)

    # Left wall: a side door and a small window, both recessed with frames.
    LX = -W / 2
    k.cut(walls, k.box("sdoor_cut", (1.2, 1.3, 2.2), at=(LX, 1.5, 1.4)))
    k.box("sdoor_leaf", (0.08, 1.28, 2.18), at=(LX + 0.19, 1.5, 1.4), mat=pb, bevel=0.02)
    k.box("sdoor_head", (0.3, 1.5, 0.12), at=(LX + 0.07, 1.5, 2.56), mat=trim, bevel=0.02)
    for s in (-1, 1):
        k.box(f"sdoor_j{s}", (0.26, 0.1, 2.2), at=(LX + 0.09, 1.5 + s * 0.7, 1.4), mat=trim, bevel=0.01)
    k.box("sdoor_handle", (0.06, 0.05, 0.22), at=(LX + 0.12, 1.05, 1.35), mat=dark, bevel=0.01)
    k.cut(walls, k.box("swin_cut", (1.2, 0.9, 0.9), at=(LX, -1.5, 1.9)))
    k.box("swin_glass", (0.05, 0.84, 0.84), at=(LX + 0.2, -1.5, 1.9), mat=glass)
    k.box("swin_head", (0.26, 1.06, 0.1), at=(LX + 0.06, -1.5, 2.4), mat=trim, bevel=0.01)
    k.box("swin_sill", (0.3, 1.1, 0.1), at=(LX + 0.08, -1.5, 1.4), mat=trim, bevel=0.01)
    for s in (-1, 1):
        k.box(f"swin_j{s}", (0.2, 0.1, 0.9), at=(LX + 0.06, -1.5 + s * 0.5, 1.9), mat=trim, bevel=0.01)

    # Back wall: two recessed air conditioner units and a stack of orange crates.
    for i, ax in enumerate((-1.8, 0.6)):
        k.cut(walls, k.box(f"bac_cut{i}", (1.1, 0.6, 0.85), at=(ax, -3.75, 2.4)))
        k.box(f"bac{i}", (0.9, 0.4, 0.65), at=(ax, -3.8, 2.4), mat=unit, bevel=0.04)
        k.cyl(f"bacfan{i}", 0.22, 0.04, at=(ax, -3.98, 2.4), rot=(90, 0, 0), mat=dark, verts=16)
        k.box(f"bacbr{i}", (0.12, 0.3, 0.12), at=(ax, -3.8, 2.04), mat=dark, bevel=0.01)
    crate = k.mat("crate", k.ORANGE, "plastic")
    crateb = k.mat("crateband", k.ORANGE_D, "plastic", wear=0.4)
    for i, (cx, cz) in enumerate(((2.0, 0.3), (2.75, 0.3), (3.5, 0.3), (2.375, 0.9), (3.125, 0.9))):
        k.box(f"crate{i}", (0.7, 0.7, 0.6), at=(cx, -4.4, cz), mat=crate, bevel=0.02)
        k.box(f"crateb{i}", (0.74, 0.7, 0.1), at=(cx, -4.4, cz + 0.2), mat=crateb, bevel=0.01)

    # The sliding door in the solid part of the front, recessed, clear down to the floor.
    dx0, dx1, dz1 = 2.0, 3.4, 2.5
    k.cut(walls, k.box("door_cut", (dx1 - dx0, 1.2, dz1 - PLINTH_H), at=((dx0 + dx1) / 2, 3.2, (PLINTH_H + dz1) / 2)))
    k.box("door_rail", (dx1 - dx0 + 0.3, 0.14, 0.12), at=((dx0 + dx1) / 2, FY - 0.1, dz1 + 0.06), mat=dark, bevel=0.02)
    for s, o in ((0, 0.34), (1, -0.34)):
        k.box(f"door_glass{s}", (0.62, 0.05, dz1 - PLINTH_H - 0.1), at=((dx0 + dx1) / 2 + o, FY - 0.2, (PLINTH_H + dz1) / 2), mat=glass)
        for zz in (PLINTH_H + 0.05, dz1 - 0.05):
            k.box(f"door_bar{s}{zz:.1f}", (0.7, 0.08, 0.1), at=((dx0 + dx1) / 2 + o, FY - 0.18, zz), mat=dark)
        for sx in (-1, 1):
            k.box(f"door_st{s}{sx}", (0.07, 0.08, dz1 - PLINTH_H), at=((dx0 + dx1) / 2 + o + sx * 0.315, FY - 0.18, (PLINTH_H + dz1) / 2), mat=dark)
    k.box("door_pull", (0.06, 0.07, 0.34), at=(dx0 + 0.62, FY - 0.14, 1.45), mat=dark, bevel=0.01)