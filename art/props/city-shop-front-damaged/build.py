"""Shop house, damaged: the City invasion look on the approved city-shop-front.

Built on the pristine model with k.base. The upper front left corner and the
roof above it are broken open, purple foam spills out and down to the ground.
The awning is torn and drooping, the shutter crumpled, the signboard fallen at
an angle on the pavement. A hole is broken in the right wall by the upstairs
window and one in the back wall, both with foam. Rubble and roof tiles lie on
the pavement in front.
"""


def build(k):
    p = k.base("city-shop-front")
    foam = k.mat("foam", k.PURPLE, "foam")
    foam_lime = k.mat("foam_lime", k.LIME, "foam")

    # Break the upper front left corner and the roof above it.
    k.cut(p["walls"], k.rock("wall_break", (3.0, 2.8, 3.0), at=(-2.6, 2.8, 4.8), seed=4, rough=0.4, detail=2))
    k.cut(p["band"], k.rock("band_break", (2.2, 1.8, 0.8), at=(-2.6, 2.8, 3.15), seed=5, rough=0.4, detail=2))
    k.cut(p["fascia"], k.rock("fascia_break", (3.0, 2.6, 1.2), at=(-2.5, 2.6, 5.5), seed=6, detail=2))
    k.cut(p["roof"], k.rock("roof_break", (3.2, 3.0, 2.6), at=(-2.3, 2.2, 6.7), seed=7, rough=0.4, detail=2))
    gone = ("hip-11", "gutter_y1", "gutter_x-1", "pipe_fl",
            "awning", "awning_valance", "awning_arm-1", "awning_arm1",
            "slat2", "slat3", "slat4", "shutter_bar",
            "sign", "sign_disc", "sign_tri", "sign_ring",
            "rw2_glass", "rw2_mull", "rw2_head", "rw2_sill", "rw2_jamb-1", "rw2_jamb1",
            "bw2_glass", "bw2_mull", "bw2_head", "bw2_sill", "bw2_jamb-1", "bw2_jamb1")
    for name in list(p):
        if name.split(".")[0] in gone:  # k.pipe parts are name.0, name.1, name.j0
            k.drop(p[name])

    # The awning torn and drooping: one half hangs steeply, a flap dangles,
    # the valance hangs loose, one support arm snapped.
    k.box("awning_torn", (4.8, 1.08, 0.07), at=(0.3, 3.42, 2.82), rot=(-42, 6, 0), mat="awn")
    k.box("awning_flap", (2.0, 0.07, 0.9), at=(-1.5, 3.88, 2.15), rot=(24, 0, -10), mat="awn")
    k.box("valance_hang", (4.8, 0.06, 0.34), at=(0.3, 3.98, 2.32), rot=(12, 0, 4), mat="awn")
    k.pipe("arm_broken", [(2.1, 3.04, 2.35), (2.3, 3.55, 1.9)], 0.04, mat="dark")

    # The shutter crumpled: torn slats heaped at the bottom, the bar fallen.
    for i, (x, rz, rx) in enumerate(((-1.3, 14, 26), (0.3, -8, -32), (1.4, 22, 18))):
        k.box(f"slat_bent{i}", (1.9, 0.07, 0.21), at=(x, 2.94, 0.4 + i * 0.16), rot=(rx, rz, 0), mat="shut", bevel=0.01)
    k.box("shutter_bar_fallen", (4.5, 0.1, 0.1), at=(0.5, 3.75, 0.18), rot=(6, 0, -10), mat="shut", bevel=0.01)

    # The signboard fallen at an angle on the pavement, its shapes beside it.
    k.box("sign_fallen", (4.4, 0.14, 0.72), at=(1.1, 3.8, 0.45), rot=(14, 0, -10), mat="trim", bevel=0.03)
    k.cyl("sign_disc_fallen", 0.26, 0.06, at=(-1.2, 4.25, 0.14), rot=(12, 6, 0), mat="box_o", verts=16)
    k.torus("sign_ring_fallen", 0.21, 0.055, at=(-1.9, 4.05, 0.1), mat="box_l")
    k.prism("sign_tri_fallen", [(-0.3, 0), (0.3, 0), (0, 0.5)], 0.06, at=(-0.3, 4.35, 0.1), rot=(90, 0, 30), mat="box_t")

    # Foam: a mass in the broken corner, a tongue down the wall, a pool by
    # the plinth, lime bubbles on top.
    k.foam_growth("growth", (2.4, 2.4, 3.0), at=(-2.1, 2.7, 3.4), mat=foam, seed=3, count=9)
    k.foam_growth("drip", (1.8, 1.6, 2.8), at=(-2.4, 3.0, 0.0), mat=foam, seed=8, count=5)
    k.foam_growth("pool", (3.2, 2.0, 0.8), at=(-2.0, 3.4, 0.0), mat=foam, seed=9, count=7)
    k.foam_growth("lime", (2.0, 1.6, 1.6), at=(-2.0, 2.9, 4.2), mat=foam_lime, seed=11, count=3)

    # A hole in the right wall by the upstairs window, foam bulging out.
    k.cut(p["walls"], k.rock("side_break", (1.6, 2.2, 2.0), at=(2.6, 1.0, 4.6), seed=12, rough=0.4, detail=2))
    k.foam_growth("side_foam", (1.4, 1.4, 1.6), at=(2.6, 1.0, 4.0), mat=foam, seed=13, count=5)
    # A hole in the back wall by the upstairs window, foam behind it.
    k.cut(p["walls"], k.rock("back_break", (1.8, 1.2, 1.8), at=(-1.2, -3.1, 4.6), seed=14, rough=0.4, detail=2))
    k.foam_growth("back_foam", (1.6, 1.2, 1.6), at=(-1.2, -3.3, 4.1), mat=foam, seed=15, count=4)

    # Rubble from the corner on the pavement, and roof tiles among it.
    k.rubble("rubble", (3.4, 1.6, 0.8), at=(-1.2, 3.4, 0.0), mat="wall", seed=2, count=6)
    k.rubble("rubble_c", (2.6, 1.2, 0.6), at=(0.9, 3.7, 0.0), mat="base", seed=5, count=4)
    for i, (x, y, r) in enumerate(((-0.4, 4.15, 20), (-1.9, 4.3, -35), (0.3, 3.7, 70))):
        k.box(f"tile{i}", (0.5, 0.35, 0.06), at=(x, y, 0.12), rot=(8, -6, r), mat="roof", bevel=0.02)
