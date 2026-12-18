"""Medium rock: three merged lumps of clearly different sizes, flat-ish bottom.

Main lump ~1.3 x 1.1 x 0.95 m, a ~0.7 m side lump on +X, a ~0.5 m low lump
on -X/-Y, lumps overlapping by a quarter to a third. A squashed moss-green
rock is sunk into the top of the main lump so only a cap shows.
"""


def build(k):
    rock = k.mat("rock", k.ROCK, "rock", colour2=k.ROCK_D, bump=1.2, scale=0.6)
    moss = k.mat("moss", k.GRASS_D, "rock", colour2=k.GRASS, bump=1.0, scale=0.6)
    # Main lump: the body of the boulder. Bottom is clamped flat, then lifted to z 0.
    k.rock("main", (1.3, 1.1, 0.95), at=(0, 0, 0.39), mat=rock, seed=7, rough=0.3)
    # Side lump: about 0.7 m across, pushed out on the +X side, a little back.
    k.rock("side", (0.7, 0.65, 0.72), at=(0.6, -0.05, 0.3), mat=rock, seed=13, rough=0.3)
    # Low lump: about 0.5 m, low and out on the -X/-Y side.
    k.rock("low", (0.5, 0.45, 0.42), at=(-0.52, -0.42, 0.16), mat=rock, seed=29, rough=0.3)
    # Moss cap: a squashed rock sunk into the top of the main lump, toward the
    # low lump, so only about 0.12 m of it shows above the stone.
    k.rock("moss_cap", (0.5, 0.4, 0.3), at=(-0.2, -0.12, 0.82), mat=moss, seed=3, rough=0.25, flat_bottom=False)
