"""Steel shelving unit: four shelves on four uprights, with boxes stored on them."""


def build(k):
    frame = k.mat("frame", k.STEEL_D, "painted", wear=0.4)
    deck = k.mat("deck", k.STEEL_L, "metal", wear=0.3)
    lip = k.mat("lip", k.ORANGE_D, "painted", wear=0.5)
    wood = k.mat("wood", k.WOOD, "wood")
    wood_d = k.mat("wood_d", k.WOOD_D, "wood")
    teal = k.mat("teal", k.TEAL, "painted", wear=0.4)

    # Uprights: 0.08 square posts, from the feet up to 2.2 m.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"upright{sx}{sy}", (0.08, 0.08, 2.16), at=(sx * 0.96, sy * 0.26, 1.12), mat=frame, bevel=0.02)
    # Feet: chunky pads under each upright, flush with the outer faces.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"foot{sx}{sy}", (0.16, 0.16, 0.04), at=(sx * 0.92, sy * 0.22, 0.02), mat=frame, bevel=0.01)
    # Top frame: two bars along X, two along Y, closing the uprights at the top.
    for sy in (-1, 1):
        k.box(f"topx{sy}", (2.0, 0.08, 0.08), at=(0, sy * 0.26, 2.16), mat=frame, bevel=0.02)
    for sx in (-1, 1):
        k.box(f"topy{sx}", (0.08, 0.44, 0.08), at=(sx * 0.96, 0, 2.16), mat=frame, bevel=0.02)
    # Back panel so the back is not blank.
    k.box("back", (1.84, 0.04, 2.02), at=(0, -0.28, 1.13), mat=k.mat("back", k.STEEL, "panel", colour2=k.STEEL_D), bevel=0.01)
    # Four shelf boards with a front lip on the +Y edge.
    for z in (0.30, 0.85, 1.40, 1.95):
        k.box(f"board{z:.2f}", (1.92, 0.52, 0.05), at=(0, 0, z), mat=deck, bevel=0.015)
        k.box(f"lip{z:.2f}", (1.84, 0.03, 0.10), at=(0, 0.245, z + 0.075), mat=lip, bevel=0.01)
    # Boxes stored on the shelves.
    k.box("box1", (0.40, 0.35, 0.30), at=(-0.55, 0.05, 0.475), mat=wood, bevel=0.02)
    k.box("box2", (0.30, 0.30, 0.25), at=(-0.05, 0.08, 0.45), mat=wood_d, bevel=0.02)
    k.box("box3", (0.45, 0.35, 0.30), at=(0.45, 0.00, 1.025), mat=teal, bevel=0.02)
    k.box("box4", (0.35, 0.30, 0.28), at=(-0.45, 0.05, 1.565), mat=wood, bevel=0.02)
    k.box("box5", (0.30, 0.30, 0.22), at=(0.25, 0.05, 2.085), mat=wood_d, bevel=0.02)
