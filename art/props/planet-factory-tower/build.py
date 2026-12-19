"""Factory tower: a stepped gunmetal tower on a rock foot, glowing windows."""


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    band = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    cap = k.mat("cap", k.PURPLE, "painted", wear=0.2)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    rivet = k.mat("rivet", k.PL_METAL_L, "metal")
    lamp = k.mat("lamp", k.SLUDGE_MINT, "glow", glow=2.5)
    win = k.mat("win", k.LIME, "glow", glow=1.8)

    k.box("foot", (8.0, 8.0, 0.8), at=(0, 0, 0.4), mat=rock, bevel=0.08)
    k.box("stripe", (7.6, 7.6, 0.3), at=(0, 0, 1.05), mat=stripe, bevel=0.02)
    k.box("tier1", (7.2, 7.2, 3.3), at=(0, 0, 2.85), mat=panel, bevel=0.05)
    k.box("band1", (7.4, 7.4, 0.28), at=(0, 0, 4.6), mat=band, bevel=0.03)
    k.box("tier2", (5.8, 5.8, 4.6), at=(0, 0, 6.9), mat=panel, bevel=0.05)
    k.box("band2", (6.0, 6.0, 0.28), at=(0, 0, 9.3), mat=band, bevel=0.03)
    k.box("tier3", (4.4, 4.4, 4.0), at=(0, 0, 11.5), mat=panel, bevel=0.05)
    k.box("cap", (4.6, 4.6, 0.28), at=(0, 0, 13.55), mat=cap, bevel=0.05)
    k.sphere("dome", 2.2, at=(0, 0, 13.7), mat=cap, segments=16, scale=(1, 1, 0.55))
    k.cyl("mast", 0.12, 1.2, at=(0, 0, 15.1), mat=rivet, verts=12)
    k.sphere("mast_lamp", 0.22, at=(0, 0, 15.78), mat=lamp, segments=12)
    # Fat pipes up the +X side, stepping in with each tier, plus a second pipe.
    k.pipe("pipe_a", [(3.65, 0.9, 0.8), (3.65, 0.9, 4.5), (3.1, 0.9, 4.7), (3.1, 0.9, 9.3), (2.45, 0.9, 9.5), (2.45, 0.9, 13.6)], 0.24, mat=rivet)
    k.pipe("pipe_b", [(3.6, -0.9, 0.8), (3.6, -0.9, 9.3), (2.4, -0.9, 9.5), (2.4, -0.9, 13.6)], 0.17, mat=band)
    for z in (4.6, 9.3):
        for i in range(4):
            k.cyl(f"bolt{z}_{i}", 0.07, 0.06, at=(-3.0 + i * 2.0, 3.75 if z < 5 else 3.05, z), rot=(90, 0, 0), mat=rivet, verts=8)
    # Vent grille on the back, and a sludge lamp on the front.
    k.box("vent", (1.4, 0.06, 0.8), at=(0, -3.62, 2.6), mat=band, bevel=0.02)
    for i in range(4):
        k.box(f"vent_bar{i}", (1.2, 0.05, 0.06), at=(0, -3.66, 2.32 + i * 0.16), mat=rivet)
    k.cyl("lamp_ring", 0.28, 0.1, at=(0, 3.62, 11.5), rot=(90, 0, 0), mat=rivet, verts=16, bevel=0.02)
    k.sphere("lamp", 0.2, at=(0, 3.62, 11.5), mat=lamp, segments=8, scale=(1, 0.45, 1))
    # Glow windows on all four faces of each tier, in purple frames.
    for half, z0 in ((3.6, 2.6), (2.9, 6.2), (2.2, 11.0)):
        for row in range(2):
            z = z0 + row * 1.7
            for pos in (-1.8, 0.0, 1.8):
                if half < 2.5:
                    pos = pos * 0.7
                for s in (-1, 1):
                    k.box(f"winf{half}_{z:.1f}_{pos}_{s}_y", (0.85, 0.08, 1.05), at=(pos, s * (half + 0.02), z), mat=band)
                    k.box(f"win{half}_{z:.1f}_{pos}_{s}_y", (0.7, 0.06, 0.9), at=(pos, s * (half + 0.05), z), mat=win)
                    k.box(f"winf{half}_{z:.1f}_{pos}_{s}_x", (0.08, 0.85, 1.05), at=(s * (half + 0.02), pos, z), mat=band)
                    k.box(f"win{half}_{z:.1f}_{pos}_{s}_x", (0.06, 0.7, 0.9), at=(s * (half + 0.05), pos, z), mat=win)
