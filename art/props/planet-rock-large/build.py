"""Large planet rock: merged plum lumps, darker patches, lighter top,
glowing mint foam bubbles on the front foot."""


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    rock_d = k.mat("rock_d", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    top = k.mat("top", k.PL_ROCK_L, "rock", colour2=k.PL_ROCK)
    bubbles = k.mat("bubbles", k.SLUDGE_MINT, "glow", glow=1.5)
    lime = k.mat("lime", k.SLUDGE, "glow", glow=1.5)

    # Main mass, sunk so its flat base sits near z 0.
    k.rock("main", (2.8, 2.4, 1.9), at=(0, 0, 0.88), mat=rock, seed=7, rough=0.28, detail=2)
    # Side and foot lumps that merge into the main mass.
    k.rock("lump_w", (1.1, 1.4, 1.1), at=(-1.2, -0.15, 0.55), mat=rock_d, seed=11, rough=0.35, detail=2)
    k.rock("lump_e", (1.0, 1.3, 1.0), at=(1.2, 0.05, 0.5), mat=rock_d, seed=13, rough=0.35, detail=2)
    k.rock("lump_back", (1.4, 1.0, 1.2), at=(0.15, -1.0, 0.6), mat=rock, seed=17, rough=0.3, detail=2)
    k.rock("lump_front", (1.25, 0.9, 1.0), at=(-0.25, 1.0, 0.45), mat=rock_d, seed=19, rough=0.3, detail=2)
    k.rock("lump_top", (1.4, 1.25, 0.85), at=(0.35, 0.05, 1.8), mat=rock, seed=23, rough=0.25, detail=2)
    # Lighter top cap, flattened and sunk into the crown.
    k.rock("cap", (1.5, 1.35, 0.55), at=(0.35, 0.05, 2.1), mat=top, seed=29, rough=0.2, detail=2)
    # Small satellite lumps on the sides and back for texture.
    k.rock("nub_sw", (0.6, 0.6, 0.5), at=(-1.3, -0.7, 0.25), mat=rock_d, seed=37, rough=0.35, detail=2)
    k.rock("nub_ne", (0.55, 0.55, 0.45), at=(1.35, 0.65, 0.2), mat=rock_d, seed=41, rough=0.35, detail=2)
    k.rock("nub_back", (0.6, 0.5, 0.55), at=(-0.5, -1.25, 0.25), mat=rock, seed=43, rough=0.35, detail=2)
    k.rock("nub_e", (0.5, 0.7, 0.6), at=(1.6, -0.35, 0.3), mat=rock, seed=47, rough=0.3, detail=2)
    k.rock("shoulder", (1.0, 1.1, 0.7), at=(-0.7, 0.3, 1.75), mat=rock_d, seed=53, rough=0.25, detail=2)
    # Glowing mint foam bubbles on the front (+Y) foot, pushed out past the rock face.
    k.foam_growth("bubbles", (1.4, 0.8, 0.9), at=(0.6, 1.45, 0), mat=bubbles, seed=4, count=8)
    # Smaller lime bubble patch in the dip between the top lumps.
    k.foam_growth("lime_top", (0.8, 0.6, 0.45), at=(-0.45, 0.15, 1.85), mat=lime, seed=6, count=6)
