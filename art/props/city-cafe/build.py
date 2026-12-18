"""Corner cafe: a small 1990s town cafe for the City shops group.

Cream render walls with a wood-panel front, two big arched windows, a recessed
glass entry, a lilac and cream striped awning over the door, two round tables with
chairs, a hanging round sign with a cup shape, flower boxes under the windows,
and a flat roof with a low teal rail. Body sits on a 7 x 7 m plaza slab,
front faces +Y, total 7.0 x 7.0 x 5.5 m.
"""

import math

W = 6.4          # wall width (x)
D = 4.8          # wall depth (y)
YC = -0.8        # wall centre in y (walls run y -3.2 .. 1.6)
FY = 1.6         # front wall face
BASE = 0.25      # plaza top / wall bottom
WTOP = 4.55      # wall top
ROOF_T = 4.75    # roof slab top


def build(k):
    wall = k.mat("wall", k.WALL_CREAM, "concrete", colour2="#e5d5ae", wear=0.3)
    wood = k.mat("wood", k.WOOD, "wood", colour2=k.WOOD_D, axis="Z")
    trim = k.mat("trim", k.CREAM, "plastic", wear=0.3)
    glass = k.mat("glass", k.GLASS, "plastic", rough=0.15)
    base = k.mat("base", k.CONCRETE, "concrete")
    roof = k.mat("roof", k.CONCRETE_L, "concrete", colour2=k.CONCRETE)
    dark = k.mat("dark", k.INK, "plastic")
    teal = k.mat("teal", k.TEAL, "painted", wear=0.2)
    awn = k.mat("awning", k.PURPLE_L, "stripes", colour2=k.CREAM)
    leaf = k.mat("leaf", k.GRASS, "grass")
    red = k.mat("red", k.RED, "plastic")
    orange = k.mat("orange", k.ORANGE, "plastic")
    white = k.mat("white", k.WHITE, "plastic", wear=0.2)
    steel = k.mat("steel", k.STEEL, "metal")

    # Plaza slab and the wall shell with the wood-panel front.
    k.box("plaza", (7.0, 7.0, BASE), at=(0, 0, BASE / 2), mat=base, bevel=0.04)
    walls = k.box("walls", (W, D, WTOP - BASE), at=(0, YC, BASE + (WTOP - BASE) / 2), mat=wall, bevel=0.05)
    panel = k.box("panel", (W, 0.1, WTOP - BASE), at=(0, FY + 0.05, BASE + (WTOP - BASE) / 2), mat=wood, bevel=0.02)
    # Vertical board strips, 0.04 m proud, every 0.25 m, clear of the openings.
    for i in range(25):
        bx = -3.0 + i * 0.25
        if abs(bx) < 0.95 or 1.1 < abs(bx) < 2.7:
            continue
        k.box(f"board{i}", (0.08, 0.04, WTOP - BASE), at=(bx, FY + 0.12, BASE + (WTOP - BASE) / 2), mat=wood, bevel=0.01)
    for s in (-1, 1):
        k.box(f"board_door{s}", (0.08, 0.04, 1.75), at=(s * 0.5, FY + 0.12, 3.6), mat=wood, bevel=0.01)

    # Corner pilasters.
    for sx in (-1, 1):
        for sy, y in ((1, 1.55), (-1, -3.15)):
            k.box(f"pilaster{sx}{sy}", (0.2, 0.2, WTOP - BASE), at=(sx * 3.15, y, BASE + (WTOP - BASE) / 2), mat=trim, bevel=0.03)

    # Flat roof slab with a low rail round it.
    k.box("roof", (6.7, 5.1, 0.2), at=(0, YC, WTOP + 0.1), mat=roof, bevel=0.04)
    for name, size, at in (
        ("rail_f", (6.6, 0.1, 0.12), (0, 1.65, 5.44)),
        ("rail_b", (6.6, 0.1, 0.12), (0, -3.25, 5.44)),
        ("rail_l", (0.1, 4.9, 0.12), (-3.25, YC, 5.44)),
        ("rail_r", (0.1, 4.9, 0.12), (3.25, YC, 5.44)),
    ):
        k.box(name, size, at=at, mat=teal, bevel=0.02)
    for i, (px, py) in enumerate(((-3.25, 1.65), (3.25, 1.65), (-3.25, -3.25), (3.25, -3.25),
                                  (-1.6, 1.65), (1.6, 1.65), (-1.6, -3.25), (1.6, -3.25))):
        k.box(f"post{i}", (0.09, 0.09, 0.63), at=(px, py, 5.065), mat=teal)

    # Arched window profile helper: flat sides up to the springline, semicircle top.
    def arch(xc, r, z0, zs, n=10):
        pts = [(xc - r, z0), (xc + r, z0), (xc + r, zs)]
        for i in range(1, n):
            a = math.pi * i / n
            pts.append((xc + r * math.cos(a), zs + r * math.sin(a)))
        pts.append((xc - r, zs))
        return pts

    # Two big arched windows on the front, one each side of the door: 1.4 m
    # wide, straight part z 0.7 to 2.2, half round top of radius 0.7. Cut with
    # a box plus a cylinder lying along Y.
    for xc in (-1.9, 1.9):
        tag = "L" if xc < 0 else "R"
        k.cut(walls, k.box(f"win_cut{tag}", (1.4, 0.7, 1.5), at=(xc, FY, 1.45)))
        k.cut(panel, k.box(f"win_cut2{tag}", (1.4, 0.7, 1.5), at=(xc, FY, 1.45)))
        k.cut(walls, k.cyl(f"win_arch{tag}", 0.7, 0.7, at=(xc, FY, 2.2), rot=(90, 0, 0), verts=20))
        k.cut(panel, k.cyl(f"win_arch2{tag}", 0.7, 0.7, at=(xc, FY, 2.2), rot=(90, 0, 0), verts=20))
        frame = k.prism(f"win_frame{tag}", arch(xc, 0.82, 0.62, 2.2), 0.14, at=(0, 1.66, 0), mat=trim)
        k.cut(frame, k.prism(f"win_frame_in{tag}", arch(xc, 0.70, 0.74, 2.2), 0.24, at=(0, 1.66, 0)))
        k.prism(f"win_glass{tag}", arch(xc, 0.69, 0.72, 2.2), 0.06, at=(0, 1.45, 0), mat=glass)
        k.box(f"win_mull{tag}", (0.07, 0.06, 2.1), at=(xc, 1.5, 1.8), mat=trim)
        k.box(f"win_bar{tag}", (1.38, 0.06, 0.07), at=(xc, 1.5, 2.2), mat=trim)
        # Flower box under the window.
        k.box(f"flowerbox{tag}", (1.5, 0.26, 0.3), at=(xc, 1.82, 0.6), mat=wood, bevel=0.02)
        k.sphere(f"leaves{tag}", 0.24, at=(xc, 1.82, 0.82), mat=leaf, scale=(2.8, 0.7, 0.6))
        for j, (dx, fm) in enumerate(((-0.4, red), (0.0, orange), (0.4, trim))):
            k.sphere(f"flower{tag}{j}", 0.07, at=(xc + dx, 1.82, 1.0), mat=fm)

    # Recessed glass entry in the middle of the front.
    k.cut(walls, k.box("door_cut", (1.5, 0.7, 2.3), at=(0, FY, 1.4)))
    k.cut(panel, k.box("door_cut2", (1.5, 0.7, 2.3), at=(0, FY, 1.4)))
    for s in (-1, 1):
        k.box(f"door_jamb{s}", (0.12, 0.16, 2.3), at=(s * 0.81, 1.62, 1.4), mat=trim, bevel=0.02)
        k.box(f"door_glass{s}", (0.68, 0.06, 2.15), at=(s * 0.37, 1.45, 1.35), mat=glass)
        k.box(f"door_pull{s}", (0.05, 0.07, 0.35), at=(s * 0.1, 1.5, 1.3), mat=dark)
    k.box("door_head", (1.74, 0.16, 0.12), at=(0, 1.62, 2.61), mat=trim, bevel=0.02)

    # Striped awning over the door (narrow, so the arched windows show), a valance and two struts.
    k.box("awning", (2.4, 1.7, 0.08), at=(0, 2.42, 2.995), rot=(-15, 0, 0), mat=awn, bevel=0.02)
    k.box("valance", (2.4, 0.07, 0.35), at=(0, 3.23, 2.575), mat=awn, bevel=0.02)
    for s in (-1, 1):
        k.pipe(f"strut{s}", [(s * 1.15, 1.68, 2.3), (s * 1.15, 2.98, 2.82)], 0.05, mat=steel)

    # Hanging round sign with a cup shape, on the right of the front.
    k.box("sign_arm", (0.1, 0.6, 0.1), at=(2.55, 1.98, 4.3), mat=dark, bevel=0.02)
    k.box("sign_hanger", (0.06, 0.06, 0.24), at=(2.55, 2.16, 4.14), mat=dark)
    k.cyl("sign_disc", 0.42, 0.07, at=(2.55, 2.16, 3.66), rot=(90, 0, 0), mat=trim, verts=24, bevel=0.02)
    k.cyl("sign_saucer", 0.2, 0.04, at=(2.55, 2.22, 3.5), mat=teal, verts=16)
    k.cyl("sign_cup", 0.12, 0.24, at=(2.55, 2.22, 3.64), mat=teal, verts=16)
    k.torus("sign_handle", 0.075, 0.022, at=(2.72, 2.22, 3.64), rot=(90, 0, 0), mat=teal)

    # Two round tables with chairs on the plaza, under the awning.
    for i, tx in enumerate((-1.7, 1.7)):
        k.cyl(f"table_top{i}", 0.5, 0.06, at=(tx, 2.65, 0.94), mat=white, verts=20, bevel=0.02)
        k.cyl(f"table_stem{i}", 0.06, 0.66, at=(tx, 2.65, 0.58), mat=steel, verts=12)
        k.cyl(f"table_foot{i}", 0.28, 0.06, at=(tx, 2.65, 0.28), mat=steel, verts=16)
    for i, (cx, cy, fb) in enumerate(((-1.7, 2.08, -1), (1.7, 2.08, -1), (-1.7, 3.22, 1), (1.7, 3.22, 1))):
        k.box(f"chair_seat{i}", (0.42, 0.42, 0.07), at=(cx, cy, 0.655), mat=teal, bevel=0.02)
        k.box(f"chair_back{i}", (0.42, 0.07, 0.45), at=(cx, cy + fb * 0.175, 0.92), mat=teal, bevel=0.02)
        k.box(f"chair_leg{i}", (0.24, 0.24, 0.37), at=(cx, cy, 0.435), mat=steel, bevel=0.02)

    # Side and back windows so every face has interest. Left side plain;
    # right side arched like the front (outline in y z, turned round Z).
    k.cut(walls, k.box("side_cut-1", (0.7, 1.3, 1.3), at=(-3.2, YC, 2.3)))
    k.box("side_glass-1", (0.06, 1.22, 1.22), at=(-3.06, YC, 2.3), mat=glass)
    k.box("side_mull-1", (0.06, 0.08, 1.2), at=(-3.09, YC, 2.3), mat=trim)
    k.box("side_sill-1", (0.2, 1.45, 0.09), at=(-3.26, YC, 1.6), mat=trim, bevel=0.02)
    k.cut(walls, k.box("side_cut1", (0.7, 1.4, 1.5), at=(3.2, YC, 1.45)))
    k.cut(walls, k.cyl("side_arch1", 0.7, 0.7, at=(3.2, YC, 2.2), rot=(0, 90, 0), verts=20))
    sframe = k.prism("side_frame1", arch(YC, 0.82, 0.62, 2.2), 0.14, at=(3.23, 0, 0), rot=(0, 0, 90), mat=trim)
    k.cut(sframe, k.prism("side_frame_in1", arch(YC, 0.70, 0.74, 2.2), 0.24, at=(3.23, 0, 0), rot=(0, 0, 90)))
    k.prism("side_glass1", arch(YC, 0.69, 0.72, 2.2), 0.06, at=(3.05, 0, 0), rot=(0, 0, 90), mat=glass)
    k.box("side_mull1", (0.06, 0.07, 2.1), at=(3.1, YC, 1.8), mat=trim)
    k.box("side_bar1", (0.06, 1.38, 0.07), at=(3.1, YC, 2.2), mat=trim)
    for i, bx in enumerate((-1.5, 1.5)):
        k.cut(walls, k.box(f"back_cut{i}", (1.2, 0.7, 1.2), at=(bx, -3.2, 2.3)))
        k.box(f"back_glass{i}", (1.12, 0.06, 1.12), at=(bx, -3.06, 2.3), mat=glass)
        k.box(f"back_sill{i}", (1.4, 0.2, 0.09), at=(bx, -3.28, 1.66), mat=trim, bevel=0.02)

    # A vent stack on the roof and an air conditioner on the back.
    k.cyl("vent", 0.13, 0.5, at=(-1.6, -2.0, 5.0), mat=white, verts=12)
    k.cyl("vent_cap", 0.2, 0.08, at=(-1.6, -2.0, 5.29), mat=dark, verts=12)
    k.box("ac", (0.45, 0.35, 0.6), at=(1.8, -3.37, 1.0), mat=white, bevel=0.04)
    k.cyl("ac_fan", 0.18, 0.05, at=(1.8, -3.56, 1.0), rot=(90, 0, 0), mat=dark, verts=16)
