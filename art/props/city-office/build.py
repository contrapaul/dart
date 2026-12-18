"""City office: a seven-storey 1990s office tower. Stepped base, bands of
blue glass between cream floor bands, a recessed lobby with glass doors,
a rooftop with a water tank, railings and a blank sign frame with
coloured panels. Closed building, front at +Y, 10 x 10 x 22 m."""


def build(k):
    wall = k.mat("wall", k.WALL_PEACH, "concrete", colour2="#e8b894", wear=0.3)
    cream = k.mat("cream", k.CREAM, "concrete", wear=0.25)
    glass = k.mat("glass", k.GLASS, "plastic", rough=0.15)
    conc = k.mat("conc", k.CONCRETE, "concrete")
    steel = k.mat("steel", k.STEEL, "painted")
    white = k.mat("white", k.WHITE, "plastic", wear=0.2)
    deck = k.mat("deck", k.CHARCOAL, "concrete")
    glow = k.mat("glow", k.CORE, "glow", glow=1)
    p_teal = k.mat("p_teal", k.TEAL, "plastic")
    p_orange = k.mat("p_orange", k.ORANGE, "plastic")
    p_lime = k.mat("p_lime", k.LIME, "plastic")

    # Stepped base: a plinth, then a 9.4 m podium, then the 8.4 m tower.
    plinth = k.box("plinth", (10, 10, 0.45), at=(0, 0, 0.225), mat=conc, bevel=0.03)
    podium = k.box("podium_low", (9.4, 9.4, 3.95), at=(0, 0, 0.45 + 3.95 / 2), mat=wall, bevel=0.04)
    k.box("podium_glass", (9.1, 9.1, 1.5), at=(0, 0, 4.4 + 0.75), mat=glass)
    k.box("podium_top", (9.4, 9.4, 0.5), at=(0, 0, 5.9 + 0.25), mat=wall, bevel=0.04)
    k.box("stripe", (9.52, 9.52, 0.16), at=(0, 0, 6.24), mat=p_teal, bevel=0.02)

    # Tower: five floors, a cream band over a blue glass band, 6.4 to 20.0.
    z = 6.4
    for i in range(5):
        k.box(f"band{i}", (8.4, 8.4, 1.0), at=(0, 0, z + 0.5), mat=cream, bevel=0.03)
        k.box(f"glass{i}", (8.1, 8.1, 1.72), at=(0, 0, z + 1.86), mat=glass)
        z += 2.72

    # Roof: kerb ring, deck, water tank, sign frame with coloured panels.
    for s in (-1, 1):
        k.box(f"kerb_x{s}", (0.25, 8.8, 0.35), at=(s * 4.275, 0, 20.175), mat=cream, bevel=0.02)
        k.box(f"kerb_y{s}", (8.3, 0.25, 0.35), at=(0, s * 4.275, 20.175), mat=cream, bevel=0.02)
    k.box("roof_deck", (8.3, 8.3, 0.12), at=(0, 0, 20.06), mat=deck)
    k.box("tank_pad", (2.0, 2.0, 0.15), at=(-2.2, -1.8, 20.195), mat=deck)
    k.cyl("tank", 0.8, 1.4, at=(-2.2, -1.8, 20.97), mat=white, verts=16, bevel=0.03)
    k.cyl("tank_cap", 0.8, 0.28, at=(-2.2, -1.8, 21.81), r2=0.2, mat=steel, verts=16)
    for s in (-1, 1):
        k.box(f"sign_post{s}", (0.28, 0.28, 0.9), at=(s * 1.7, 3.3, 20.57), mat=steel, bevel=0.02)
    k.box("sign_frame", (4.1, 0.3, 0.98), at=(0, 3.3, 21.51), mat=steel, bevel=0.03)
    for x, m in ((-1.3, p_teal), (0, p_orange), (1.3, p_lime)):
        k.box(f"panel_{m.name}", (1.15, 0.08, 0.7), at=(x, 3.49, 21.51), mat=m, bevel=0.02)

    # Recessed lobby in the podium front: a 4 m wide notch, 1.3 m deep.
    cutter = k.box("lobby_cut", (4.0, 2.0, 4.15), at=(0, 4.4, 1.975))
    k.cut(podium, cutter)
    k.cut(plinth, k.box("plinth_cut", (4.0, 2.0, 4.15), at=(0, 4.4, 1.975)))
    k.box("door_frame", (3.9, 0.15, 4.0), at=(0, 3.475, 2.0), mat=steel, bevel=0.02)
    for s in (-1, 1):
        k.box(f"door_glass{s}", (1.75, 0.08, 3.4), at=(s * 0.92, 3.62, 1.8), mat=glass)
        k.box(f"door_pull{s}", (0.06, 0.08, 0.6), at=(s * 0.14, 3.7, 1.4), mat=steel)
    k.box("lobby_lamp", (3.6, 0.25, 0.1), at=(0, 3.7, 3.98), mat=glow)

    # Mullions divide the glass bands: two per side on every floor.
    for i in range(5):
        zc = 8.26 + i * 2.72
        for u in (-1.35, 1.35):
            k.box(f"tm_x{i}_{u}", (0.1, 0.06, 1.72), at=(u, 4.08, zc), mat=cream)
            k.box(f"tm_xb{i}_{u}", (0.1, 0.06, 1.72), at=(u, -4.08, zc), mat=cream)
            k.box(f"tm_y{i}_{u}", (0.06, 0.1, 1.72), at=(4.08, u, zc), mat=cream)
            k.box(f"tm_yb{i}_{u}", (0.06, 0.1, 1.72), at=(-4.08, u, zc), mat=cream)
    for u in (-2.275, 2.275):
        k.box(f"pm_x{u}", (0.1, 0.06, 1.5), at=(u, 4.58, 5.15), mat=cream)
        k.box(f"pm_xb{u}", (0.1, 0.06, 1.5), at=(u, -4.58, 5.15), mat=cream)
        k.box(f"pm_y{u}", (0.06, 0.1, 1.5), at=(4.58, u, 5.15), mat=cream)
        k.box(f"pm_yb{u}", (0.06, 0.1, 1.5), at=(-4.58, u, 5.15), mat=cream)

    # Corner pilasters on the tower, from the podium roof to the kerb.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"pilaster{sx}{sy}", (0.45, 0.45, 13.6), at=(sx * 4.2, sy * 4.2, 13.2), mat=cream, bevel=0.03)

    # Railing round the roof deck: posts stand on the deck, a rail on top.
    for u in (-4, -2, 0, 2, 4):
        k.box(f"rail_f{u}", (0.09, 0.09, 0.83), at=(u, 4.0, 20.535), mat=steel)
        k.box(f"rail_b{u}", (0.09, 0.09, 0.83), at=(u, -4.0, 20.535), mat=steel)
    for u in (-2, 0, 2):
        k.box(f"rail_l{u}", (0.09, 0.09, 0.83), at=(-4.0, u, 20.535), mat=steel)
        k.box(f"rail_r{u}", (0.09, 0.09, 0.83), at=(4.0, u, 20.535), mat=steel)
    for s in (-1, 1):
        k.box(f"rail_topx{s}", (8.18, 0.1, 0.1), at=(0, s * 4.0, 20.95), mat=steel, bevel=0.02)
        k.box(f"rail_topy{s}", (0.1, 8.18, 0.1), at=(s * 4.0, 0, 20.95), mat=steel, bevel=0.02)

    # Interest on the other sides: air conditioners on the podium back,
    # downpipes on the tower back.
    for x, z in ((2.0, 1.6), (-2.2, 3.2)):
        k.box(f"ac{z}", (0.7, 0.45, 0.6), at=(x, -4.775, z), mat=white, bevel=0.03)
        k.box(f"ac_grille{z}", (0.5, 0.06, 0.4), at=(x, -4.97, z), mat=deck)
    for x in (-2.5, 2.5):
        k.pipe(f"downpipe{x}", [(x, -4.12, 20.0), (x, -4.12, 6.0)], 0.07, mat=steel)