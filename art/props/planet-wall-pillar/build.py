"""Factory wall pillar: plum rock foot, gunmetal panel body, riveted
purple bands, purple cap, and a round mint lamp on top. 0.9 x 0.9 x 4.6 m.
Front at +Y."""


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    band = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    cap = k.mat("cap", k.PURPLE, "painted", wear=0.2)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    rivet = k.mat("rivet", k.PL_METAL_L, "metal")
    lamp = k.mat("lamp", k.SLUDGE_MINT, "glow", glow=2.5)

    k.box("foot", (0.9, 0.9, 0.5), at=(0, 0, 0.25), mat=rock, bevel=0.06)
    k.box("stripe", (0.82, 0.82, 0.3), at=(0, 0, 0.65), mat=stripe, bevel=0.02)
    k.box("body", (0.78, 0.78, 3.0), at=(0, 0, 2.3), mat=panel, bevel=0.03)
    for z in (1.5, 2.8, 3.9):
        k.box(f"band{z}", (0.84, 0.84, 0.22), at=(0, 0, z), mat=band, bevel=0.03)
        for s in (-1, 1):
            for t in (-0.25, 0.25):
                k.cyl(f"rivet{z}_{s}_{t:+.2f}_y", 0.045, 0.04,
                      at=(t, s * 0.41, z), rot=(90, 0, 0), mat=rivet, verts=8)
            k.cyl(f"rivet{z}_{s}_x", 0.045, 0.04,
                  at=(s * 0.41, 0, z), rot=(0, 90, 0), mat=rivet, verts=8)
    k.box("cap", (0.9, 0.9, 0.5), at=(0, 0, 4.05), mat=cap, bevel=0.05)
    k.cyl("lamp_ring", 0.20, 0.12, at=(0, 0, 4.36), mat=rivet, verts=16, bevel=0.02)
    k.sphere("lamp", 0.16, at=(0, 0, 4.46), mat=lamp, segments=12, scale=(1, 1, 0.85))
