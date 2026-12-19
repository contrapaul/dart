"""Raw foam heap: purple and lime foam lumps spilled on plum rock."""


def build(k):
    purple = k.mat("foam_purple", k.PURPLE, "foam")
    purple_d = k.mat("foam_purple_d", k.PURPLE_D, "foam")
    lime = k.mat("foam_lime", k.LIME, "foam")
    lime_l = k.mat("foam_lime_l", k.LIME_L, "foam")
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    rock_l = k.mat("rock_l", k.PL_ROCK_L, "rock", colour2=k.PL_ROCK)
    glow = k.mat("glow", k.SLUDGE, "glow", glow=2.0)

    # Plum rock foot lumps, flattened, spreading to the 3 m footprint.
    for i, (x, y, r, m) in enumerate([
            (0.0, 0.0, 0.8, rock), (-0.9, 0.5, 0.5, rock_l),
            (0.95, 0.4, 0.5, rock), (-0.8, -0.65, 0.45, rock),
            (0.9, -0.6, 0.45, rock_l), (0.0, -1.0, 0.42, rock),
            (0.0, 1.0, 0.42, rock_l), (-1.08, 0.0, 0.38, rock),
            (1.08, -0.05, 0.38, rock)]):
        k.sphere(f"foot{i}", r, at=(x, y, r * 0.45), mat=m,
                 scale=(1, 1, 0.45), segments=6)

    # Main heap: fused foam lumps, largest low in the middle, smaller up.
    lumps = [
        (0.0, 0.0, 0.55, 0.55, purple),
        (-0.75, 0.35, 0.42, 0.42, lime),
        (0.8, 0.3, 0.42, 0.4, purple),
        (-0.55, -0.55, 0.4, 0.4, lime_l),
        (0.65, -0.55, 0.4, 0.38, purple_d),
        (0.0, 0.9, 0.36, 0.34, lime),
        (-0.95, -0.1, 0.34, 0.32, purple),
        (1.05, -0.15, 0.34, 0.32, lime),
        (0.15, -0.85, 0.34, 0.32, purple),
        (-0.2, 0.15, 0.75, 0.38, lime),
        (0.35, -0.1, 0.8, 0.36, purple),
        (-0.45, 0.55, 1.05, 0.3, purple),
        (0.5, 0.45, 1.1, 0.3, lime_l),
        (0.02, 0.05, 1.33, 0.28, purple),
    ]
    for i, (x, y, z, r, m) in enumerate(lumps):
        k.sphere(f"lump{i}", r, at=(x, y, z), mat=m,
                 scale=(1, 1, 0.9), segments=6)

    # Small bubbles and foam tufts round the foot and between lumps.
    k.foam_growth("tuft_a", (0.7, 0.5, 0.4), at=(-0.95, 0.85, 0.05), mat=lime, seed=4, count=2)
    k.foam_growth("tuft_b", (0.7, 0.5, 0.4), at=(1.0, 0.8, 0.05), mat=purple, seed=7, count=2)
    k.foam_growth("tuft_c", (0.7, 0.5, 0.35), at=(0.0, -1.2, 0.05), mat=lime_l, seed=9, count=2)
    k.foam_growth("tuft_d", (0.6, 0.45, 0.3), at=(-1.2, -0.45, 0.05), mat=purple_d, seed=12, count=1)
    for i, (x, y, z, r) in enumerate([(-0.85, 0.15, 0.62, 0.14), (0.9, -0.05, 0.6, 0.13),
                                       (0.1, 0.75, 0.55, 0.12), (-0.35, -0.75, 0.5, 0.12)]):
        k.sphere(f"bubble{i}", r, at=(x, y, z), mat=glow, segments=6)
