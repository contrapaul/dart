"""Office tower, damaged: the city-office after the invasion. Built on the
pristine model with k.base. The upper front left corner is broken open over
the top three floors and through the roof edge, purple foam clings to the
broken edge and runs down the front to the second floor, the roof sign has
fallen into a rubble heap at the corner, and the back windows are dark with
a small growth on the back corner. Front stays at +Y, 10 x 10 x 22 m."""


def build(k):
    p = k.base("city-office")
    foam = k.mat("foam", k.PURPLE, "foam")
    foam_lime = k.mat("foam_lime", k.LIME, "foam")
    dark = k.mat("glass_dark", "#2a3542", "plastic", rough=0.2)

    # 1. A big bite out of the upper front left corner, over the top three
    # floors and through the roof edge, cutting walls, floor bands, glass
    # bands and the corner rails. One jagged rock cutter, detail 2.
    bite = (6.4, 6.4, 9.0)
    targets = ("band2", "band3", "band4", "glass2", "glass3", "glass4",
               "pilaster-11", "kerb_x-1", "kerb_y1", "roof_deck",
               "rail_topx1", "rail_topy-1")
    for name in targets:
        k.cut(p[name], k.rock(f"break_{name}", bite, at=(-3.3, 3.3, 16.6),
                              seed=4, rough=0.4, detail=2))
    # Window mullions at the broken corner and the corner rail post are gone.
    for name in ("tm_x2_-1.35", "tm_x3_-1.35", "tm_x4_-1.35",
                 "tm_yb2_1.35", "tm_yb3_1.35", "tm_yb4_1.35", "rail_f-4"):
        k.drop(p[name])
    k.box("rail_bent", (0.9, 0.09, 0.09), at=(-5.1, 4.8, 0.3), rot=(25, 10, 40), mat="steel")

    # 2. Two more window bands dark, so the whole tower reads hollow.
    for n in ("glass0", "glass1", "glass2", "glass3", "glass4"):
        p[n].data.materials[0] = dark

    # 3. The roof sign has fallen: posts and frame gone, the frame lying in
    # the rubble heap at the corner with its panels scattered round it.
    for name in ("sign_post-1", "sign_post1", "sign_frame",
                 "panel_p_teal", "panel_p_orange", "panel_p_lime"):
        k.drop(p[name])
    k.box("sign_fallen", (4.1, 0.3, 0.98), at=(-4.9, 5.1, 0.45), rot=(90, 0, 45),
          mat="steel", bevel=0.03)
    for i, (x, y, rz, m) in enumerate(((-6.0, 4.8, 15, "p_teal"), (-4.6, 6.0, -40, "p_orange"),
                                       (-5.6, 5.9, 70, "p_lime"))):
        k.box(f"panel_loose{i}", (1.15, 0.08, 0.7), at=(x, y, 0.06), rot=(90, 0, rz), mat=m, bevel=0.02)

    # 4. Foam: a mass on the floor of the bite (low, so the broken floors show), a tongue down the front to the second
    # floor, a heap on the ground at the base, lime bubbles, and one on the
    # back corner.
    k.foam_growth("growth", (4.2, 3.6, 3.2), at=(-3.4, 3.4, 12.6), mat=foam, seed=3, count=10)
    k.foam_growth("drip", (2.0, 1.4, 8.0), at=(-3.5, 4.25, 8.6), mat=foam, seed=8, count=8)
    k.foam_growth("heap", (4.0, 2.4, 1.2), at=(-4.9, 5.5, 0.15), mat=foam, seed=9, count=8)
    k.foam_growth("lime", (1.2, 1.0, 1.0), at=(-3.0, 3.0, 14.6), mat=foam_lime, seed=11, count=3)
    k.foam_growth("growth_back", (1.6, 1.5, 2.2), at=(-4.0, -4.0, 7.6), mat=foam, seed=6, count=4)

    # 5. A big rubble heap on the ground at the foot of the broken corner,
    # in wall and base (concrete) materials, with the fallen sign in it.
    k.rubble("rubble", (3.2, 3.2, 1.4), at=(-5.1, 5.1, 0.0), mat="wall", seed=2, count=9)
    k.rubble("rubble_c", (2.4, 2.4, 0.9), at=(-5.5, 5.5, 0.0), mat="conc", seed=8, count=5)