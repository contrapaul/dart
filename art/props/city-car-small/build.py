"""Small city car: a boxy 1990s kei car, sky blue with a cream stripe,
round headlights, chunky bumpers, four wheels with hubcaps. Front at +Y."""


def build(k):
    body = k.mat("body", k.SKY, "painted", wear=0.25)
    cream = k.mat("cream", k.CREAM, "plastic", wear=0.2)
    glass = k.mat("glass", k.GLASS, "plastic", rough=0.15)
    tyre = k.mat("tyre", k.INK, "rubber")
    steel = k.mat("steel", k.STEEL_D, "painted", wear=0.3)

    # Main masses: lower body, cabin, roof cap. Wheel bottoms sit on z 0.
    k.box("body", (1.44, 3.24, 0.62), at=(0, 0, 0.65), mat=body, bevel=0.07)
    k.box("cabin", (1.34, 1.80, 0.62), at=(0, -0.10, 1.24), mat=body, bevel=0.08)
    k.box("roof", (1.26, 1.70, 0.08), at=(0, -0.10, 1.57), mat=body, bevel=0.03)
    # Cream stripe band wrapping the body sides.
    k.box("stripe", (1.48, 3.28, 0.12), at=(0, 0, 0.72), mat=cream, bevel=0.02)
    # Four wheels on the X axis, with cream hubcaps.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"wheel{sx}{sy}", 0.28, 0.18, at=(sx * 0.66, sy * 1.05, 0.28),
                  rot=(0, 90, 0), mat=tyre, verts=16, bevel=0.02)
            k.cyl(f"hub{sx}{sy}", 0.13, 0.20, at=(sx * 0.66, sy * 1.05, 0.28),
                  rot=(0, 90, 0), mat=cream, verts=12, bevel=0.01)
    # Chunky bumpers, front (+Y) and back.
    k.box("bumper_f", (1.50, 0.18, 0.24), at=(0, 1.62, 0.40), mat=steel, bevel=0.05)
    k.box("bumper_r", (1.50, 0.18, 0.24), at=(0, -1.62, 0.40), mat=steel, bevel=0.05)
    # Big glass insets: windscreen, back window, two side windows per side.
    k.box("win_front", (1.10, 0.10, 0.44), at=(0, 0.78, 1.22), mat=glass, bevel=0.02)
    k.box("win_back", (1.10, 0.10, 0.40), at=(0, -0.98, 1.22), mat=glass, bevel=0.02)
    for sx in (-1, 1):
        for wy, wl in ((0.38, 0.52), (-0.45, 0.55)):
            k.box(f"win_side{sx}{wy}", (0.09, wl, 0.40), at=(sx * 0.66, wy, 1.22),
                  mat=glass, bevel=0.02)
    # Round headlights on the front, red tail lights on the back.
    lamp = k.mat("lamp", k.CORE, "glow", glow=1)
    tail = k.mat("tail", k.RED, "plastic", glow=1)
    for sx in (-1, 1):
        k.sphere(f"head{sx}", 0.10, at=(sx * 0.48, 1.60, 0.82), mat=lamp, segments=10)
        k.box(f"tail{sx}", (0.18, 0.07, 0.14), at=(sx * 0.50, -1.63, 0.82),
              mat=tail, bevel=0.02)
    # Dark grille between the headlights, and a small exhaust at the back.
    k.box("grille", (0.56, 0.10, 0.14), at=(0, 1.62, 0.80), mat=steel, bevel=0.02)
    k.cyl("exhaust", 0.045, 0.18, at=(0.42, -1.68, 0.26), rot=(90, 0, 0),
          mat=steel, verts=12, bevel=0.01)
    # Door handles and wing mirrors on both sides.
    for sx in (-1, 1):
        k.box(f"handle{sx}", (0.05, 0.15, 0.05), at=(sx * 0.73, -0.05, 0.84),
              mat=steel, bevel=0.01)
        k.box(f"mirror{sx}", (0.08, 0.10, 0.09), at=(sx * 0.71, 0.72, 1.30),
              mat=steel, bevel=0.02)
