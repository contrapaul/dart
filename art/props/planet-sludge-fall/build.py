"""Sludge fall: a 4 x 4 m river piece stepping down 2 m.

The -Y channel sits 2 m higher than the +Y channel. Sludge pours over a
rounded metal lip in a glowing curtain. Rock banks follow the step.
Matches planet-sludge-straight: 2.4 m channel, banks 0.6 m below the top.
"""

CH = 2.4
BANK = 0.8
HI, LO = 3.0, 1.0
Y_HI, Y_LO = -0.4, 0.4  # step faces at these y positions


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    bed = k.mat("bed", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    sludge = k.mat("sludge", k.SLUDGE, "glow", glow=2)
    rail = k.mat("rail", k.PL_METAL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.PL_METAL_L, "metal")
    foam = k.mat("foam", k.SLUDGE_MINT, "glow", glow=1.5)
    purple = k.mat("purple", k.PURPLE, "painted", wear=0.3)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="X")

    # Beds and sludge: upper top at HI - 0.6, lower top at LO - 0.6.
    # The upper channel stands on solid rock down to the ground (Claude's review).
    k.box("bed_hi", (CH + 0.2, 1.6, HI - 0.6), at=(0, -1.2, (HI - 0.6) / 2), mat=bed, bevel=0.04)
    k.box("bed_lo", (CH + 0.2, 1.6, 0.3), at=(0, 1.2, LO - 0.6 - 0.15), mat=bed)
    k.box("sludge_hi", (CH + 0.1, 1.6, 0.12), at=(0, -1.2, HI - 0.6), mat=sludge)
    k.box("sludge_lo", (CH + 0.1, 1.6, 0.12), at=(0, 1.2, LO - 0.6), mat=sludge)

    # Banks follow the step: tall at -Y, short at +Y, short across the drop.
    for s in (-1, 1):
        x = s * (CH / 2 + BANK / 2)
        k.box(f"bank_hi{s}", (BANK, 1.6, HI), at=(x, -1.2, HI / 2), mat=rock, bevel=0.08)
        k.box(f"bank_lo{s}", (BANK, 1.6, LO), at=(x, 1.2, LO / 2), mat=rock, bevel=0.08)
        k.box(f"bank_mid{s}", (BANK, 0.8, LO), at=(x, 0, LO / 2), mat=rock, bevel=0.08)
        for y, z in ((-1.2, HI), (1.2, LO)):
            k.box(f"rail{s}_{int(y)}", (0.2, 1.6, 0.08), at=(s * (CH / 2 + 0.12), y, z - 0.04), mat=rail, bevel=0.02)
            for dy in (-0.6, 0, 0.6):
                k.cyl(f"bolt{s}_{int(y)}_{dy}", 0.05, 0.04, at=(s * (CH / 2 + 0.12), y + dy, z - 0.02), mat=bolt, verts=8)
        for i, y in enumerate((-1.55, -0.7, 1.0, 1.55)):
            k.rock(f"lump{s}_{i}", (0.5, 0.8, 0.5), at=(s * (CH / 2 + 0.05), y, (HI if y < 0 else LO) - 0.45),
                   mat=rock, seed=20 + i + (s + 1) * 7, rough=0.25, detail=1)

    # The rounded metal lip and the glowing curtain over the 2 m drop.
    k.cyl("lip", 0.28, CH + 0.4, at=(0, -0.4, HI - 0.65), rot=(0, 90, 0), mat=rail, verts=20)
    k.box("drop_stripe", (CH, 0.1, 0.24), at=(0, 0.42, LO - 0.35), mat=stripe, bevel=0.03)
    k.box("curtain", (CH - 0.1, 0.08, HI - LO - 0.1), at=(0, -0.38, (HI - 0.65 + LO - 0.5) / 2 + 0.05), mat=sludge)
    k.box("curtain_mint", (CH - 0.5, 0.04, HI - LO - 0.35), at=(0, -0.33, (HI - 0.65 + LO - 0.5) / 2 + 0.05), mat=foam)
    k.foam_growth("pool_foam", (1.8, 0.7, 0.5), at=(0, 0.15, LO - 0.55), mat=foam, seed=4)
    # Purple trim bands on the bank faces at the drop, three bolts each.
    for s in (-1, 1):
        k.box(f"trim{s}", (0.1, 0.8, 0.24), at=(s * (CH / 2 + 0.02), -0.8, HI - 0.85), mat=purple, bevel=0.03)
        for dy in (-0.25, 0, 0.25):
            k.cyl(f"trimbolt{s}_{dy}", 0.04, 0.05, at=(s * (CH / 2 + 0.09), -0.8 + dy, HI - 0.85), rot=(0, 90, 0), mat=bolt, verts=8)
    # Bubbles on both levels.
    for i, (x, y, z, r) in enumerate(((-0.6, -1.5, HI - 0.55, 0.18), (0.5, -0.8, HI - 0.55, 0.22),
                                       (-0.3, 1.4, LO - 0.55, 0.2), (0.6, 1.7, LO - 0.55, 0.14))):
        k.sphere(f"bubble{i}", r, at=(x, y, z), mat=foam, segments=10, scale=(1, 1, 0.6))
