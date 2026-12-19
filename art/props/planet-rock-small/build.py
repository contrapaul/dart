"""Small planet rock: one plum lump with satellite lumps, a lighter
top, and a glowing lime foam cluster in a crack on the front (+Y)."""


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    rock_l = k.mat("rock_l", k.PL_ROCK_L, "rock", colour2=k.PL_ROCK)
    rock_d = k.mat("rock_d", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    foam = k.mat("foam", k.LIME, "glow", glow=2)

    # Main mass, centred so the flat bottom sits at z 0.
    k.rock("main", (0.95, 0.8, 0.68), at=(0, 0, 0.36), mat=rock, seed=1, rough=0.3, detail=2)
    # Satellite lumps merged into the mass on the sides and foot.
    k.rock("lump_left", (0.38, 0.5, 0.42), at=(-0.4, -0.08, 0.22), mat=rock_d, seed=2, rough=0.35, detail=2)
    k.rock("lump_right", (0.36, 0.45, 0.38), at=(0.4, 0.1, 0.2), mat=rock, seed=3, rough=0.35, detail=2)
    k.rock("lump_back", (0.55, 0.35, 0.35), at=(0.03, -0.34, 0.18), mat=rock, seed=4, rough=0.3, detail=2)
    k.rock("lump_front", (0.42, 0.32, 0.35), at=(-0.12, 0.32, 0.18), mat=rock_d, seed=5, rough=0.35, detail=2)
    # A lighter cap on the top.
    k.rock("cap", (0.6, 0.5, 0.2), at=(0.04, 0.0, 0.64), mat=rock_l, seed=6, rough=0.2, detail=2)
    # Glowing lime foam bubbles growing out of a crack on the front.
    k.foam_growth("crack", (0.34, 0.16, 0.22), at=(0.26, 0.36, 0.28), mat=foam, seed=7, count=5)
    k.sphere("bubble0", 0.07, at=(0.2, 0.42, 0.32), mat=foam, segments=8)
