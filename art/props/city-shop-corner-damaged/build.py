"""Corner store, damaged: built on the approved city-shop-corner with k.base.

The right half of the glass front is smashed out and the wall and roof above
it are broken open, purple foam pours out of the window and the doorway and
spreads on the pavement, the stripe band hangs loose at one end, rubble on
the plinth, and the side window, a back AC unit and the crate stack are
knocked about.
"""


def build(k):
    p = k.base("city-shop-corner")
    foam = k.mat("foam", k.PURPLE, "foam")
    foam_lime = k.mat("foam_lime", k.LIME, "foam")

    # Smashed front: a jagged hole over the right half of the window and the
    # pier to the door, and the roof slab and parapet above it broken open.
    k.cut(p["walls"], k.rock("front_break", (3.8, 2.4, 3.8), at=(0.7, 3.3, 2.2), seed=4, rough=0.4, detail=2))
    # The same break tears through the head, sill, band and band line.
    for part, seed in (("front_head", 14), ("front_sill", 15), ("band", 16), ("band_line", 17)):
        k.cut(p[part], k.rock(f"{part}_cut", (3.8, 2.4, 3.8), at=(0.7, 3.3, 2.2), seed=seed, rough=0.4, detail=2))
    k.cut(p["roof_slab"], k.rock("roof_break", (3.4, 2.6, 1.4), at=(0.8, 3.0, 4.6), seed=7, rough=0.4, detail=2))
    k.cut(p["par_f"], k.rock("par_break", (3.4, 1.6, 1.2), at=(0.8, 3.3, 4.8), seed=6, detail=2))
    # The band torn through at the break and again at its right end.
    k.cut(p["band"], k.rock("band_break", (1.6, 1.0, 1.4), at=(3.9, 3.4, 3.5), seed=5, detail=2))
    # Ragged break in the wall above the right half of the shop window.
    k.cut(p["walls"], k.rock("win_break", (3.0, 2.0, 2.0), at=(0.3, 3.4, 3.5), seed=21, rough=0.4, detail=2))
    gone = ("mull3", "mull4", "mull5", "dot2", "dot3", "dot4", "dot5", "door_glass1",
            "swin_glass", "swin_head", "bac1", "bacfan1", "bacbr1", "crate4")
    for name in list(p):
        stem = name.split(".")[0]
        if stem in gone or stem.startswith(("door_bar1", "door_st1")) or (stem.startswith("goods") and stem[6] in "4567"):
            k.drop(p[name])
    # The right half of each shelf row is smashed out too.
    for i, z in enumerate((0.95, 1.5, 2.05)):
        k.cut(p[f"shelf{i}"], k.box(f"shelf_cut{i}", (3.0, 0.6, 0.4), at=(0.4, 3.0, z)))
    # The band hangs loose, bent down at the left of the break.
    k.box("band_hang", (1.4, 0.1, 0.55), at=(2.85, 3.55, 3.05), rot=(25, 0, -10), mat="band", bevel=0.02)
    # A parapet fragment lying on the plinth in front.
    k.box("par_piece", (0.7, 0.35, 0.16), at=(1.9, 3.6, 0.38), rot=(10, -6, 40), mat="trim", bevel=0.02)
    # The tipped crate from the back stack, on its side.
    k.box("crate_tipped", (0.7, 0.7, 0.6), at=(3.6, -4.4, 0.35), rot=(90, 0, 0), mat="crate", bevel=0.02)
    # Goods boxes scattered and tilted on the pavement in front.
    for g, (gx, gy, rz) in enumerate(((0.0, 3.8, 25), (-1.0, 3.6, -40), (1.0, 3.85, 60))):
        k.box(f"goods_f{g}", (0.5, 0.3, 0.4), at=(gx, gy, 0.5), rot=(15, 20, rz),
              mat=("goodsA", "goodsB", "goodsC")[g], bevel=0.01)

    # Side wall broken above the side window.
    k.cut(p["walls"], k.rock("side_break", (1.8, 1.8, 2.4), at=(-4.2, -1.5, 3.2), seed=9, rough=0.4, detail=2))
    # Back wall broken around the second AC unit.
    k.cut(p["walls"], k.rock("back_break", (1.8, 1.6, 2.0), at=(0.6, -3.8, 2.4), seed=12, rough=0.4, detail=2))

    # Foam: a mass pouring out of the smashed window, a pour out of the
    # doorway, a spread on the pavement, lime on top of the mass, and a
    # small growth out of the hole in the back wall.
    k.foam_growth("growth", (3.0, 2.4, 2.6), at=(0.4, 3.7, 0.7), mat=foam, seed=3, count=10)
    k.foam_growth("pour", (1.6, 1.6, 2.2), at=(2.7, 3.6, 0.4), mat=foam, seed=8, count=6)
    k.foam_growth("pool", (5.0, 2.0, 0.6), at=(0.6, 3.9, 0.0), mat=foam, seed=9, count=9)
    k.foam_growth("lime", (1.4, 1.2, 1.2), at=(0.5, 3.6, 2.6), mat=foam_lime, seed=11, count=3)
    k.foam_growth("backfoam", (1.2, 1.2, 1.4), at=(0.6, -4.05, 1.6), mat=foam, seed=13, count=4)

    # Rubble from the front break under the broken roof edge, and from the
    # back break on the ground outside.
    k.rubble("rubble", (2.4, 0.7, 0.6), at=(0.7, 3.25, 0.3), mat="wall", seed=2, count=6)
    k.rubble("rubble_b", (1.0, 0.55, 0.35), at=(0.4, -4.3, 0.0), mat="base", seed=5, count=4)