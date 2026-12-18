"""Large boulder: taller than the player, a few big facets, moss cap on top.

Main lump ~2.7 x 2.2 x 2.0 m with a big side lump on +X, a front lump on +Y,
a low lump in front, all overlapping by a quarter to a third. Lower lumps use
icosphere detail 2 so their facets read big and chunky. A squashed
moss-green rock is sunk into the top so only a cap shows.
"""


def build(k):
    rock = k.mat("rock", k.ROCK, "rock", colour2=k.ROCK_D, bump=1.2, scale=0.6)
    moss = k.mat("moss", k.GRASS_D, "rock", colour2=k.GRASS, bump=1.0, scale=0.6)
    # Main lump: the body of the boulder, over 2 m tall. Bottom clamped flat.
    k.rock("main", (2.55, 2.15, 2.3), at=(0, 0, 1.08), mat=rock, seed=5, rough=0.28)
    # Side lump: big, on the +X side, pushed a little back.
    k.rock("side", (1.5, 1.3, 1.3), at=(0.95, -0.25, 0.55), mat=rock, seed=11, rough=0.3, detail=2)
    # Front lump: on the +Y side, out to the left.
    k.rock("front", (1.3, 1.1, 1.0), at=(-0.75, 0.8, 0.48), mat=rock, seed=17, rough=0.3, detail=2)
    # Low lump: small, low, out on the +X/+Y front corner.
    k.rock("low", (1.0, 0.9, 0.6), at=(0.7, 0.95, 0.25), mat=rock, seed=23, rough=0.3, detail=2)
    # Moss cap: a flattened moss rock sunk into the top of the main lump, over
    # its peak, so only 0.08 to 0.12 m of it rises above the stone and its edge
    # disappears into the rock.
    k.rock("moss_cap", (1.1, 0.9, 0.35), at=(0.35, 0, 2.22), mat=moss, seed=3, rough=0.2, detail=2, flat_bottom=False)
