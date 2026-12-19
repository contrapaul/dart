"""Sludge puddle: irregular mint sludge discs with a lumpy rock rim."""

import math


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    sludge = k.mat("sludge", k.SLUDGE_MINT, "glow", glow=2)
    bubble = k.mat("bubble", k.SLUDGE_MINT, "glow", glow=1.5)

    # Three overlapping flat glow discs make an irregular blob, not an oval.
    k.cyl("sludge0", 0.80, 0.04, at=(-0.08, 0.0, 0.02), mat=sludge, verts=16).scale = (1.40, 0.85, 1.0)
    k.cyl("sludge1", 0.44, 0.04, at=(0.82, -0.26, 0.02), mat=sludge, verts=16).scale = (1.35, 1.0, 1.0)
    k.cyl("sludge2", 0.42, 0.04, at=(-0.88, 0.30, 0.02), mat=sludge, verts=16).scale = (1.20, 1.05, 1.0)

    # Eight uneven rock lumps round an oval, some touching, different sizes.
    rim = [
        (0.10, 0.44, 0.30, 0.14, 11),
        (0.85, 0.28, 0.24, 0.09, 27),
        (1.45, 0.38, 0.28, 0.16, 43),
        (2.10, 0.24, 0.22, 0.08, 58),
        (2.75, 0.44, 0.30, 0.18, 71),
        (3.55, 0.30, 0.26, 0.12, 83),
        (4.35, 0.40, 0.28, 0.15, 97),
        (5.45, 0.26, 0.24, 0.11, 109),
    ]
    for i, (a, sx, sy, sz, seed) in enumerate(rim):
        k.rock(f"rim{i}", (sx, sy, sz), at=(1.22 * math.cos(a), 0.78 * math.sin(a), sz / 2 - 0.01),
               rot=(0, 0, -math.degrees(a)), mat=rock, seed=seed, rough=0.35, detail=1)

    # Foam bubbles sitting on the sludge surface.
    k.sphere("bubble0", 0.12, at=(-0.45, 0.25, 0.14), mat=bubble, segments=8)
    k.sphere("bubble1", 0.08, at=(0.55, -0.20, 0.10), mat=bubble, segments=8)
