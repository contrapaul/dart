"""Silo group: three domed gunmetal silos of 10, 8 and 7 m, joined near
the top by walkways and pipes, on a plum rock plinth. Front at +Y."""


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    bandm = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    capm = k.mat("cap", k.PURPLE, "painted", wear=0.2)
    light = k.mat("light", k.PL_METAL_L, "metal")
    glow = k.mat("glow", k.SLUDGE, "glow", glow=2.5)
    mint = k.mat("mint", k.SLUDGE_MINT, "glow", glow=2.0)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")

    k.box("plinth", (8.0, 6.0, 0.3), at=(0, 0, 0.15), mat=rock, bevel=0.08)
    k.box("stripe", (7.6, 5.6, 0.22), at=(0, 0, 0.42), mat=stripe, bevel=0.03)

    silos = [(-2.55, 10.0), (0.0, 8.0), (2.55, 7.0)]
    R = 1.2
    for i, (x, H) in enumerate(silos):
        body_h = H - 1.2
        k.cyl(f"silo{i}", R, body_h, at=(x, 0, 0.5 + body_h / 2), mat=panel, verts=24, bevel=0.02)
        k.sphere(f"dome{i}", R, at=(x, 0, H - 1.2), mat=capm, segments=16, lunes=[capm, capm])
        k.cyl(f"rim{i}", R + 0.06, 0.18, at=(x, 0, H - 1.2), mat=light, verts=24, bevel=0.02)
        k.cyl(f"foot{i}", R + 0.18, 0.35, at=(x, 0, 0.68), mat=bandm, verts=24, bevel=0.03)
        for z in (3.0, 5.0):
            if z < body_h - 0.4:
                k.torus(f"band{i}_{z}", R + 0.03, 0.07, at=(x, 0, 0.5 + z), mat=bandm)
        k.cyl(f"cap{i}", 0.22, 0.24, at=(x, 0, H - 0.12), mat=light, verts=12, bevel=0.02)
        # Glowing level window on the front, in a metal frame.
        k.box(f"winframe{i}", (0.6, 0.08, 0.9), at=(x, R + 0.02, 2.6), mat=light, bevel=0.02)
        k.box(f"win{i}", (0.44, 0.06, 0.74), at=(x, R + 0.05, 2.6), mat=glow, bevel=0.02)
        k.box(f"winbar{i}", (0.44, 0.04, 0.06), at=(x, R + 0.08, 2.6), mat=light)

    # Horizontal pipe joining all three bodies at 6.5 m, plus a drop pipe.
    k.pipe("pipe", [(-2.55, 0, 5.8), (0, 0, 5.8), (2.55, 0, 5.8)], 0.18, mat=light)
    k.pipe("drop", [(2.55, 0, 5.8), (2.55, 0, 3.0)], 0.15, mat=light)
    k.cyl("valve", 0.22, 0.12, at=(0, 0, 5.8), rot=(90, 0, 0), mat=capm, verts=12)
    # One walkway along the front at 5.2 m, joining all three, bracketed to
    # each silo, with posts and purple rails (Claude's review: the walkways
    # were hidden in the narrow gaps between the silos).
    WY, WZ, WL = R + 0.55, 5.2, 6.6
    k.box("walk", (WL, 0.9, 0.12), at=(0, WY, WZ), mat=light, bevel=0.02)
    for i, (x, _) in enumerate(silos):
        k.box(f"bracket{i}", (0.2, 0.8, 0.2), at=(x, R + 0.1, WZ - 0.12), mat=light, bevel=0.02)
    for j, px in enumerate((-3.2, -1.6, 0.0, 1.6, 3.2)):
        k.cyl(f"post{j}", 0.05, 1.0, at=(px, WY + 0.4, WZ + 0.55), mat=light, verts=8)
    k.box("rail_top", (WL, 0.08, 0.08), at=(0, WY + 0.4, WZ + 1.06), mat=capm, bevel=0.02)
    k.box("rail_mid", (WL, 0.05, 0.05), at=(0, WY + 0.4, WZ + 0.55), mat=light)
    k.box("lampbase", (0.3, 0.3, 0.5), at=(-3.4, 2.4, 0.75), mat=bandm, bevel=0.03)
    k.box("lamp", (0.3, 0.3, 0.3), at=(-3.4, 2.4, 1.17), mat=mint, bevel=0.04)
    k.box("lampcap", (0.38, 0.38, 0.06), at=(-3.4, 2.4, 1.35), mat=capm, bevel=0.02)
