"""Loaded pallet: a chunky wood pallet with a stack of shrink-wrapped cartons.

Total size 1.2 x 1.0 x 1.3 m. Front is +Y. Bottom at z 0.
"""


def build(k):
    wood = k.mat("wood", k.WOOD, "wood", colour2=k.WOOD_D)
    carton = k.mat("carton", k.SAND, "plastic", wear=0.3)
    wrap = k.mat("wrap", k.CREAM, "plastic", wear=0.4)
    tape = k.mat("tape", k.WOOD_D, "plastic")
    seam = k.mat("seam", "#e6dcc4", "plastic")

    # Pallet: 1.2 x 1.0, deck top at z 0.15.
    # Three bottom boards running along X.
    for i, y in enumerate((-0.43, 0.0, 0.43)):
        k.box(f"bot{i}", (1.2, 0.14, 0.024), at=(0, y, 0.012), mat=wood, bevel=0.008)
    # Three runners running along Y, from z 0.024 to 0.128.
    for i, x in enumerate((-0.555, 0.0, 0.555)):
        k.box(f"run{i}", (0.09, 1.0, 0.104), at=(x, 0, 0.076), mat=wood, bevel=0.012)
    # Five deck boards running along X, top at z 0.15.
    for i, y in enumerate((-0.42, -0.21, 0.0, 0.21, 0.42)):
        k.box(f"deck{i}", (1.2, 0.15, 0.022), at=(0, y, 0.139), mat=wood, bevel=0.008)

    # Carton stack, z 0.15 to 1.29, plus tape to 1.30.
    # Bottom layer: four big cartons, 2 x 2.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"c1{sx}{sy}", (0.56, 0.46, 0.40), at=(sx * 0.29, sy * 0.245, 0.35), mat=carton, bevel=0.015)
    # Middle layer: three cartons side by side.
    for i, x in enumerate((-0.38, 0.0, 0.38)):
        k.box(f"c2{i}", (0.36, 0.90, 0.38), at=(x, 0, 0.74), mat=carton, bevel=0.015)
    # Top layer: two cartons, exposed above the wrap.
    for sx in (-1, 1):
        k.box(f"c3{sx}", (0.50, 0.42, 0.36), at=(sx * 0.27, 0, 1.11), mat=carton, bevel=0.015)
        # A tape strip across the top of each, flush with z 1.30.
        k.box(f"tape{sx}", (0.44, 0.08, 0.02), at=(sx * 0.27, 0, 1.29), mat=tape, bevel=0.004)

    # Shrink wrap: a pale bundle around the lower stack, up to z 1.24.
    k.box("wrap", (1.18, 0.98, 1.09), at=(0, 0, 0.695), mat=wrap, bevel=0.04)
    # Film seam bands on the front and back of the wrap.
    for s in (-1, 1):
        for z in (0.50, 0.92):
            k.box(f"seam{s}{z}", (1.18, 0.015, 0.04), at=(0, s * 0.492, z), mat=seam, bevel=0.004)
