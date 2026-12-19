"""Glowing bubble cluster on a low plum rock base."""


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    rock_l = k.mat("rock_l", k.PL_ROCK_L, "rock", colour2=k.PL_ROCK)
    lime = k.mat("lime", k.SLUDGE, "glow", glow=2.0)
    mint = k.mat("mint", k.SLUDGE_MINT, "glow", glow=2.0)
    foam_l = k.mat("foam_lime", k.LIME, "foam")
    foam_p = k.mat("foam_purple", k.PURPLE, "foam")

    # Low plum rock base, flattened lumps overlapping at the foot.
    k.sphere("base", 0.60, at=(0, 0, 0.27), mat=rock, scale=(1, 1, 0.45), segments=5)
    k.sphere("base_l", 0.40, at=(-0.32, 0.22, 0.25), mat=rock_l, scale=(1, 1, 0.45), segments=5)
    k.sphere("base_r", 0.38, at=(0.35, -0.18, 0.24), mat=rock, scale=(1, 1, 0.45), segments=5)
    k.sphere("base_b", 0.35, at=(0.05, -0.42, 0.23), mat=rock_l, scale=(1, 1, 0.45), segments=5)

    # Main bubbles: (x, y, z, radius, material), diameters 0.2 to 0.6 m.
    bubbles = [
        (0.0, 0.0, 0.85, 0.30, lime),
        (-0.30, 0.24, 0.55, 0.22, mint),
        (0.32, 0.26, 0.52, 0.20, lime),
        (0.34, -0.28, 0.50, 0.24, mint),
        (-0.36, -0.26, 0.48, 0.20, lime),
        (0.0, -0.38, 0.46, 0.21, mint),
        (-0.10, 0.40, 0.44, 0.17, lime),
        (0.12, 0.06, 0.60, 0.16, mint),
        (-0.24, -0.04, 0.36, 0.13, lime),
    ]
    for i, (x, y, z, r, m) in enumerate(bubbles):
        k.sphere(f"bubble{i}", r, at=(x, y, z), mat=m, segments=5)
    # Small foam clusters at the foot, joining bubbles to rock.
    k.foam_growth("foam_f", (0.45, 0.4, 0.3), at=(0.28, 0.38, 0.22), mat=foam_l, seed=3, count=2)
    k.foam_growth("foam_p", (0.4, 0.35, 0.26), at=(-0.42, -0.28, 0.20), mat=foam_p, seed=5, count=2)
