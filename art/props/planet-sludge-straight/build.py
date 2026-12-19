"""Sludge river: the reference for the Planet ground and Planet sludge groups.

A 4 x 4 x 1 m straight piece of river along Y: a channel 2.4 m wide between
two plum rock banks, glowing lime sludge 0.6 m below the bank top, a few
foam bubbles on it, and metal edge rails along both banks. Exactly 4 m long
so pieces join end to end.
"""

L, H = 4.0, 1.0          # length along Y and bank height
CH = 2.4                 # channel width
BANK = (4.0 - CH) / 2    # each bank's width


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    bed = k.mat("bed", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    sludge = k.mat("sludge", k.SLUDGE, "glow", glow=2)
    rail = k.mat("rail", k.PL_METAL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.PL_METAL_L, "metal")
    foam = k.mat("foam", k.SLUDGE_MINT, "glow", glow=1.5)

    # The bed under the channel, and the two banks.
    k.box("bed", (CH + 0.2, L, 0.3), at=(0, 0, 0.15), mat=bed)
    for s in (-1, 1):
        x = s * (CH / 2 + BANK / 2)
        k.box(f"bank{s}", (BANK, L, H), at=(x, 0, H / 2), mat=rock, bevel=0.08)
        # Lumps along the inner face, so the bank is not a flat wall.
        for i, y in enumerate((-1.4, -0.3, 0.9)):
            k.rock(f"lump{s}_{i}", (0.5, 0.9, 0.5), at=(s * (CH / 2 + 0.05), y, 0.55 + 0.1 * (i % 2)),
                   mat=rock, seed=10 + i + (s + 1) * 5, rough=0.25, detail=1)
        # The edge rail: a flat steel lip along the inner edge, bolted.
        k.box(f"rail{s}", (0.2, L, 0.12), at=(s * (CH / 2 + 0.12), 0, H + 0.04), mat=rail, bevel=0.03)
        for y in (-1.5, -0.5, 0.5, 1.5):
            k.cyl(f"bolt{s}_{y}", 0.05, 0.04, at=(s * (CH / 2 + 0.12), y, H + 0.11), mat=bolt, verts=8)
    # The sludge, 0.6 m below the bank top, with bubbles on it.
    k.box("sludge", (CH + 0.1, L, 0.12), at=(0, 0, H - 0.6), mat=sludge)
    for i, (x, y, r) in enumerate(((-0.6, -1.2, 0.18), (0.4, 0.3, 0.24), (-0.2, 1.4, 0.14), (0.8, -0.4, 0.12))):
        k.sphere(f"bubble{i}", r, at=(x, y, H - 0.55), mat=foam, segments=10, scale=(1, 1, 0.6))
