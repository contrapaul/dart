"""Factory wall: the reference for the Planet factory and Planet decor groups.

A 4.0 x 0.6 x 4.0 m wall of the Foamer planet: gunmetal panels on a plum
rock foot, riveted purple bands, a lime hazard stripe band over the foot,
a purple cap, and one round sludge lamp on the front. Front at +Y; the back
has the same bands so it reads from both sides.
"""

W, T, H = 4.0, 0.6, 4.0


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    band = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    cap = k.mat("cap", k.PURPLE, "painted", wear=0.2)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    rivet = k.mat("rivet", k.PL_METAL_L, "metal")
    lamp = k.mat("lamp", k.SLUDGE, "glow", glow=2.5)

    # The rock foot, a little proud of the wall, and the stripe band over it.
    k.box("foot", (W, T, 0.6), at=(0, 0, 0.3), mat=rock, bevel=0.06)
    k.box("stripe", (W, T - 0.08, 0.3), at=(0, 0, 0.75), mat=stripe, bevel=0.02)
    # The panelled body, recessed between the bands.
    k.box("body", (W, T - 0.16, H - 1.25), at=(0, 0, 0.9 + (H - 1.25) / 2), mat=panel, bevel=0.03)
    # Two riveted bands, and the cap on top.
    for z in (1.9, 3.1):
        k.box(f"band{z}", (W, T - 0.06, 0.22), at=(0, 0, z), mat=band, bevel=0.03)
        for x in (-1.6, -0.8, 0.0, 0.8, 1.6):
            for s in (-1, 1):
                k.cyl(f"rivet{z}_{x}_{s}", 0.05, 0.04, at=(x, s * (T / 2 - 0.01), z), rot=(90, 0, 0), mat=rivet, verts=8)
    k.box("cap", (W, T, 0.25), at=(0, 0, H - 0.125), mat=cap, bevel=0.05)
    # Ribs at the ends and the middle, so the joint between walls reads.
    for x in (-W / 2 + 0.1, 0.0, W / 2 - 0.1):
        k.box(f"rib{x:+.1f}", (0.2, T - 0.04, H - 1.15), at=(x, 0, 0.9 + (H - 1.15) / 2), mat=band, bevel=0.03)
    # A round sludge lamp on the front, between the bands, in a metal ring.
    k.cyl("lamp_ring", 0.26, 0.1, at=(-1.0, T / 2 - 0.06, 2.5), rot=(90, 0, 0), mat=rivet, verts=16, bevel=0.02)
    k.sphere("lamp", 0.19, at=(-1.0, T / 2 - 0.06, 2.5), mat=lamp, segments=12, scale=(1, 0.45, 1))
    # A vent grille on the back.
    k.box("vent", (1.0, 0.06, 0.6), at=(1.0, -T / 2 + 0.06, 2.5), mat=band, bevel=0.02)
    for i in range(4):
        k.box(f"vent_bar{i}", (0.9, 0.05, 0.05), at=(1.0, -T / 2 + 0.02, 2.32 + i * 0.12), mat=rivet)
