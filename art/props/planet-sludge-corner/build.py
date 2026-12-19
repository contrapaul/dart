"""Sludge river corner: a 4 x 4 x 1 m corner piece for the Sludge river,
Planet sludge group. The 2.4 m channel comes in at the -Y edge and turns
90 degrees to leave at the +X edge, both centred on the tile edges so it
lines up with planet-sludge-straight. Same plum banks, bolted edge rails,
lime sludge 0.6 m below the bank top and mint bubbles as the reference.
Written by Claude after Glimmer's round 1 (a straight channel, PLANET-01).
"""

S, H = 4.0, 1.0
C = 1.2          # half the channel width
B = (S / 2 - C)  # bank width, 0.8 m


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    bed = k.mat("bed", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    sludge = k.mat("sludge", k.SLUDGE, "glow", glow=2)
    rail = k.mat("rail", k.PL_METAL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.PL_METAL_L, "metal")
    foam = k.mat("foam", k.SLUDGE_MINT, "glow", glow=1.5)

    k.box("bed", (S, S, 0.3), at=(0, 0, 0.15), mat=bed)
    # The outer bank: an L round the -X side and the +Y side.
    k.box("bank_w", (B, S, H), at=(-S / 2 + B / 2, 0, H / 2), mat=rock, bevel=0.08)
    k.box("bank_n", (S - B, B, H), at=(B / 2, S / 2 - B / 2, H / 2), mat=rock, bevel=0.08)
    # The inner bank: the square in the +X, -Y corner.
    k.box("bank_in", (B, B, H), at=(S / 2 - B / 2, -S / 2 + B / 2, H / 2), mat=rock, bevel=0.08)
    # Lumps on the inner faces of the outer bank.
    for i, (x, y) in enumerate(((-C - 0.05, -1.2), (-C - 0.05, 0.1), (-0.3, C + 0.05), (1.0, C + 0.05))):
        k.rock(f"lump{i}", (0.6, 0.6, 0.5), at=(x, y, 0.6), mat=rock, seed=12 + i, rough=0.25, detail=1)
    # Rails along the bank edges, bolted.
    k.box("rail_w", (0.2, S, 0.12), at=(-C - 0.12, 0, H + 0.04), mat=rail, bevel=0.03)
    k.box("rail_n", (S - B + 0.1, 0.2, 0.12), at=(B / 2 - 0.05, C + 0.12, H + 0.04), mat=rail, bevel=0.03)
    k.box("rail_in_x", (0.2, B, 0.12), at=(C + 0.12, -S / 2 + B / 2, H + 0.04), mat=rail, bevel=0.03)
    k.box("rail_in_y", (B, 0.2, 0.12), at=(S / 2 - B / 2, -C - 0.12, H + 0.04), mat=rail, bevel=0.03)
    for i, (x, y) in enumerate(((-C - 0.12, -1.5), (-C - 0.12, -0.5), (-C - 0.12, 0.5), (-C - 0.12, 1.5),
                                (0.0, C + 0.12), (1.0, C + 0.12), (C + 0.12, -1.6), (1.6, -C - 0.12))):
        k.cyl(f"bolt{i}", 0.05, 0.04, at=(x, y, H + 0.11), mat=bolt, verts=8)
    # The sludge fills the bend, 0.6 m below the bank top.
    k.box("sludge", (S - B + 0.05, S - B + 0.05, 0.12), at=(B / 2, -B / 2, H - 0.6), mat=sludge)
    for i, (x, y, r) in enumerate(((-0.4, -1.3, 0.18), (0.2, 0.2, 0.24), (1.4, -0.2, 0.14), (-0.6, 0.6, 0.12))):
        k.sphere(f"bubble{i}", r, at=(x, y, H - 0.55), mat=foam, segments=10, scale=(1, 1, 0.6))
