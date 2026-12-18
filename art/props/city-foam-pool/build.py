"""Foam spill: a wide flat pool of purple foam on the ground, low merged
blobs with a few bigger bubbles and lime specks. Walkable, under 0.35 m."""
import math
import random


def build(k):
    foam = k.mat("foam", k.PURPLE, "foam")
    foam_lime = k.mat("foam_lime", k.LIME, "foam")
    rnd = random.Random(5)

    # The main spill: 18 blobs at seeded random positions, heavily
    # overlapping. Big near the middle, small at the edge. Each rests on
    # z 0 and its top stays under 0.35 m, so r * sz is capped at 0.17.
    for i in range(18):
        x = rnd.uniform(-1.05, 1.05)
        y = rnd.uniform(-1.05, 1.05)
        d = min(math.hypot(x, y), 1.5)
        r = rnd.uniform(0.35, 0.9) * (1.25 - 0.45 * d / 1.5)
        sz = min(rnd.uniform(0.25, 0.35), 0.17 / r)
        k.sphere(f"blob{i}", r, at=(x, y, r * sz), mat=foam,
                 scale=(1, 1, sz), segments=7)

    # A few small separate splashes just outside the main spill.
    for i in range(4):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(1.35, 1.6)
        r = rnd.uniform(0.25, 0.33)
        sz = min(rnd.uniform(0.25, 0.35), 0.17 / r)
        k.sphere(f"splash{i}", r, at=(d * math.cos(a), d * math.sin(a), r * sz),
                 mat=foam, scale=(1, 1, sz), segments=6)

    # Six raised bubbles in clusters, almost round, tops at 0.325 m.
    # A bubble too big for the 0.35 m cap gets its radius trimmed.
    bubbles = []
    for cx, cy in ((-0.55, 0.45), (0.6, -0.35), (0.15, 0.9)):
        for j in range(2):
            r = rnd.uniform(0.15, 0.3)
            zs = rnd.uniform(0.8, 0.95)
            r = min(r, 0.1625 / zs)
            x = cx + rnd.uniform(-0.22, 0.22)
            y = cy + rnd.uniform(-0.22, 0.22)
            bubbles.append((x, y, 0.325 - r * zs, r, zs))
    for i, (x, y, z, r, zs) in enumerate(bubbles):
        k.sphere(f"bubble{i}", r, at=(x, y, z), mat=foam,
                 scale=(1, 1, zs), segments=7)

    # Lime specks only on three of the bubbles, perched on top.
    for i, bi in enumerate((0, 3, 4)):
        x, y, z, r, zs = bubbles[bi]
        sr = rnd.uniform(0.04, 0.055)
        k.sphere(f"speck{i}", sr, at=(x + rnd.uniform(-0.04, 0.04),
                 y + rnd.uniform(-0.04, 0.04), z + r * zs - 0.42 * sr),
                 mat=foam_lime, scale=(1, 1, 0.7), segments=5)
