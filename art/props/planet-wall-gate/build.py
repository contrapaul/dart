"""Factory wall gateway: 4.0 x 0.6 x 4.5 m, 3.0 x 3.5 m opening clear to floor.
Gunmetal panels on plum rock feet, purple bands, lime hazard frame, rolled-up
shutter at the top, sludge lamps either side. Matches planet-wall-4m. Front +Y.
"""

W, T, H = 4.0, 0.6, 4.5
PIER = 0.5


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    band = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    cap = k.mat("cap", k.PURPLE, "painted", wear=0.2)
    stripe_x = k.mat("stripe_x", k.LIME, "stripes", axis="Y")
    stripe_z = k.mat("stripe_z", k.LIME, "stripes", axis="X")
    rivet = k.mat("rivet", k.PL_METAL_L, "metal")
    lamp = k.mat("lamp", k.SLUDGE, "glow", glow=2.5)
    shutter = k.mat("shutter", k.PL_METAL_D, "panel", colour2=k.PL_METAL_L, wear=0.3)

    # Rock feet and stripe bands under each pier only, opening stays clear.
    for sx in (-1, 1):
        x = sx * (W / 2 - PIER / 2)
        k.box(f"foot{sx}", (PIER, T, 0.6), at=(x, 0, 0.3), mat=rock, bevel=0.06)
        k.box(f"stripe{sx}", (PIER, T - 0.08, 0.3), at=(x, 0, 0.75), mat=stripe_x, bevel=0.02)
        k.box(f"pier{sx}", (PIER, T - 0.16, 2.6), at=(x, 0, 2.2), mat=panel, bevel=0.03)
        for z in (1.9, 3.1):
            k.box(f"band{sx}_{z}", (PIER, T - 0.06, 0.22), at=(x, 0, z), mat=band, bevel=0.03)
            for s in (-1, 1):
                k.cyl(f"rivet{sx}_{z}_{s}", 0.05, 0.04, at=(x, s * 0.26, z), rot=(90, 0, 0), mat=rivet, verts=8)
    # Lintel above the opening and purple cap on top.
    k.box("lintel", (W, T - 0.16, 0.75), at=(0, 0, 3.875), mat=panel, bevel=0.03)
    k.box("lintel_band", (W, T - 0.06, 0.2), at=(0, 0, 3.6), mat=band, bevel=0.03)
    for x in (-1.6, -0.8, 0.0, 0.8, 1.6):
        for s in (-1, 1):
            k.cyl(f"lintel_rivet{x}_{s}", 0.05, 0.04, at=(x, s * 0.26, 3.6), rot=(90, 0, 0), mat=rivet, verts=8)
    k.box("cap", (W, T, 0.25), at=(0, 0, H - 0.125), mat=cap, bevel=0.05)
    # Hazard-stripe frame edging the opening, front and back.
    for s in (-1, 1):
        for sx in (-1, 1):
            k.box(f"frame_v{sx}_{s}", (0.14, 0.06, 3.5), at=(sx * 1.5, s * (T / 2 - 0.03), 1.75), mat=stripe_z, bevel=0.02)
        k.box(f"frame_top{s}", (3.0, 0.06, 0.14), at=(0, s * (T / 2 - 0.03), 3.5), mat=stripe_x, bevel=0.02)
    # Rolled-up shutter at the top of the opening, front face.
    k.cyl("shutter_drum", 0.22, 3.0, at=(0, 0.06, 4.05), rot=(0, 90, 0), mat=shutter, verts=16, bevel=0.02)
    k.box("shutter_cover", (3.0, 0.05, 0.45), at=(0, 0.26, 3.78), mat=shutter, bevel=0.02)
    for i in range(4):
        k.box(f"shutter_slats{i}", (2.9, 0.04, 0.05), at=(0, 0.28, 3.62 + i * 0.1), mat=rivet, bevel=0.01)
    # Sludge lamps on each pier, front and back.
    for sx in (-1, 1):
        x = sx * (W / 2 - PIER / 2)
        for s in (-1, 1):
            k.cyl(f"lamp_ring{sx}_{s}", 0.2, 0.08, at=(x, s * 0.27, 2.5), rot=(90, 0, 0), mat=rivet, verts=16, bevel=0.02)
            k.sphere(f"lamp{sx}_{s}", 0.16, at=(x, s * 0.28, 2.5), mat=lamp, segments=10, scale=(1, 0.45, 1))
