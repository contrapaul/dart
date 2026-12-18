"""Flower bed: a raised wooden planter box with dirt and two rows of round
toy flowers (discs on stems) in orange, purple and cream, with a contrasting
centre dot and leaf blobs at the stem bases.

Outer shell 1.6 x 0.8 m, walls 0.34 m high, corner posts rising to 0.42 m as
trim. Dirt fills the box to 0.26 m. Ten flowers in two rows of five along X,
tallest in the middle, reaching under the 0.5 m catalogue height. Wood grain
runs along each plank: axis X on the long walls, axis Y on the short ends.
"""


def build(k):
    wood_x = k.mat("wood_x", k.WOOD, "wood", colour2=k.WOOD_D, axis="X")
    wood_y = k.mat("wood_y", k.WOOD, "wood", colour2=k.WOOD_D, axis="Y")
    trim = k.mat("trim", k.WOOD_D, "wood", colour2=k.WOOD, axis="Z", wear=0.3)
    dirt = k.mat("dirt", k.DIRT, "dirt", colour2=k.DIRT_D)
    stem = k.mat("stem", k.GRASS, "plastic")
    leaf = k.mat("leaf", k.GRASS, "plastic")
    petals = [k.mat("petal_orange", k.ORANGE, "plastic"),
              k.mat("petal_purple", k.PURPLE, "plastic"),
              k.mat("petal_cream", k.CREAM, "plastic")]
    core = k.mat("core", k.CORE, "plastic")
    ink = k.mat("ink", k.INK, "plastic")

    # Four walls: two long ones along X, two short ones between them.
    # Grain follows the plank: X on the long sides, Y on the short ends.
    k.box("wall_front", (1.6, 0.08, 0.34), at=(0, 0.36, 0.17), mat=wood_x, bevel=0.02, segments=1)
    k.box("wall_back", (1.6, 0.08, 0.34), at=(0, -0.36, 0.17), mat=wood_x, bevel=0.02, segments=1)
    k.box("wall_left", (0.08, 0.64, 0.34), at=(-0.76, 0, 0.17), mat=wood_y, bevel=0.02, segments=1)
    k.box("wall_right", (0.08, 0.64, 0.34), at=(0.76, 0, 0.17), mat=wood_y, bevel=0.02, segments=1)
    # Chunky corner posts, flush with the outside, rising above the walls.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"post_{sx}{sy}", (0.12, 0.12, 0.42), at=(sx * 0.74, sy * 0.34, 0.21),
                  mat=trim, bevel=0.03, segments=1)
    # Dirt fill, touching the wall insides and overlapping the posts.
    k.box("dirt", (1.44, 0.64, 0.26), at=(0, 0, 0.13), mat=dirt, bevel=0.01, segments=1)

    # Two rows of five toy flowers: stem, big round disc head, centre dot.
    xs = [-0.56, -0.28, 0.0, 0.28, 0.56]
    hs = [0.20, 0.24, 0.28, 0.24, 0.20]       # stems 0.2 to 0.28 m tall
    rs = [0.12, 0.135, 0.15, 0.135, 0.12]     # discs 0.12 to 0.15 m radius
    order = [0, 1, 2, 1, 0]                   # orange, purple, cream, purple, orange
    for row, y in enumerate((-0.16, 0.16)):
        for i, (x, h, r) in enumerate(zip(xs, hs, rs)):
            petal = petals[order[i]]
            # Cream petals get an ink centre, the rest a warm core, so every
            # flower has a contrasting dot.
            dot = ink if order[i] == 2 else core
            k.cyl(f"stem_{row}{i}", 0.028, h, at=(x, y, 0.26 + h / 2), mat=stem, verts=8)
            k.cyl(f"head_{row}{i}", r, 0.03, at=(x, y, 0.26 + h + 0.015), mat=petal, verts=12)
            k.cyl(f"dot_{row}{i}", 0.04, 0.045, at=(x, y, 0.26 + h + 0.015), mat=dot, verts=8)

    # A few leaf blobs at the stem bases: small squashed grass-green spheres.
    leaves = [(0, -0.56, -0.06, 0.05), (0, -0.28, 0.06, -0.05), (1, 0.0, -0.06, 0.05),
              (1, 0.28, 0.06, -0.05), (0, 0.56, 0.05, -0.06), (1, -0.28, -0.05, 0.06)]
    for n, (row, x, dx, dy) in enumerate(leaves):
        y = -0.16 if row == 0 else 0.16
        k.sphere(f"leaf_{n}", 0.055, at=(x + dx, y + dy, 0.265), mat=leaf,
                 scale=(1.5, 0.9, 0.4), segments=5)
