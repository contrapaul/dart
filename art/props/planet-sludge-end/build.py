"""Sludge outflow: the start of a sludge river.

A 4 x 4 m river piece along Y. Two plum rock banks, a rock bank closing
the -Y end, and a fat metal pipe through that bank pouring glowing lime
sludge into the channel. The +Y end is open.
"""

L, H = 4.0, 1.6          # piece length and side bank height
CH = 2.4                 # channel width
BANK = (4.0 - CH) / 2    # each side bank width


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    bed = k.mat("bed", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    sludge = k.mat("sludge", k.SLUDGE, "glow", glow=2)
    rail = k.mat("rail", k.PL_METAL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.PL_METAL_L, "metal")
    foam = k.mat("foam", k.SLUDGE_MINT, "glow", glow=1.5)
    purple = k.mat("purple", k.PURPLE, "painted", wear=0.3)
    pipe_mat = k.mat("pipe", k.PL_METAL_D, "painted", wear=0.3)
    pipe_light = k.mat("pipelight", k.PL_METAL_L, "metal")

    # Bed, side banks from y -1 to 2, and the full height end bank.
    k.box("bed", (CH + 0.2, L, 0.3), at=(0, 0, 0.15), mat=bed)
    for s in (-1, 1):
        x = s * (CH / 2 + BANK / 2)
        k.box(f"bank{s}", (BANK, 3.0, H), at=(x, 0.5, H / 2), mat=rock, bevel=0.08)
        for i, y in enumerate((-0.6, 0.45, 1.5)):
            k.rock(f"lump{s}_{i}", (0.5, 0.9, 0.5), at=(s * (CH / 2 + 0.05), y, 0.55 + 0.1 * (i % 2)),
                   mat=rock, seed=20 + i + (s + 1) * 5, rough=0.25, detail=1)
        k.box(f"rail{s}", (0.2, 3.0, 0.12), at=(s * (CH / 2 + 0.12), 0.5, H + 0.04), mat=rail, bevel=0.03)
        for y in (-0.6, 0.45, 1.5):
            k.cyl(f"bolt{s}_{y}", 0.05, 0.04, at=(s * (CH / 2 + 0.12), y, H + 0.11), mat=bolt, verts=8)
    k.box("endbank", (4.0, 1.0, 2.5), at=(0, -1.5, 1.25), mat=rock, bevel=0.08)
    k.box("endcap", (4.0, 1.0, 0.15), at=(0, -1.5, 2.42), mat=purple, bevel=0.04)
    for i, x in enumerate((-1.65, 1.65)):
        k.rock(f"endrock{i}", (0.55, 0.8, 0.55), at=(x, -1.5, 0.6), mat=rock, seed=40 + i, rough=0.3, detail=1)

    # Fat pipe through the end bank, elbow down, pouring into the channel.
    k.pipe("pipe", [(0, -1.75, 1.9), (0, -0.7, 1.9), (0, -0.7, 1.32)], 0.45, mat=pipe_mat, verts=16)
    for y in (-1.05,):
        k.cyl(f"flange{y}", 0.56, 0.12, at=(0, y, 1.9), rot=(90, 0, 0), mat=pipe_light, verts=16)
    k.cyl("stream", 0.32, 0.96, at=(0, -0.7, 0.86), mat=sludge, verts=16)
    k.foam_growth("splash", (1.2, 1.0, 0.4), at=(0, -0.55, 0.38), mat=foam, seed=7)

    # Sludge 0.6 m below the side bank tops, with bubbles.
    k.box("sludge", (CH + 0.1, 3.0, 0.12), at=(0, 0.5, H - 0.6), mat=sludge)
    for i, (x, y, r) in enumerate(((-0.6, -0.4, 0.18), (0.4, 0.7, 0.24), (-0.2, 1.5, 0.14), (0.8, -0.8, 0.12))):
        k.sphere(f"bubble{i}", r, at=(x, y, H - 0.55), mat=foam, segments=10, scale=(1, 1, 0.6))
