"""Blossom tree: a wide flowering tree in a round stone edging, twisting
trunk and branches, broad flat topped canopy of soft foam clumps in three
shades, fallen petal patches on the ground."""

import math, random


def build(k):
    stone = k.mat("stone", k.CONCRETE, "concrete")
    soil = k.mat("soil", k.DIRT, "dirt")
    wood = k.mat("wood", k.WOOD, "wood", colour2=k.WOOD_D, axis="Z")
    # Three foam shades for the blossom, soft bubbly texture.
    blossom = [k.mat("bloom_a", k.PURPLE_L, "foam"),
               k.mat("bloom_b", k.CREAM, "foam"),
               k.mat("bloom_c", k.WHITE, "foam")]

    # Round stone edging and a soil disc inside it, bottom at z 0.
    k.torus("edging", 1.35, 0.16, at=(0, 0, 0.16), mat=stone, major=24, minor=10)
    k.cyl("soil", 1.30, 0.14, at=(0, 0, 0.07), mat=soil, verts=24)

    # Twisting trunk: a pipe zig-zagging up from the soil to z 3.5.
    k.pipe("trunk", [(0, 0, 0.05), (0.18, 0.12, 0.9), (-0.12, 0.18, 1.8),
                     (0.14, -0.10, 2.6), (0, 0.05, 3.1), (0, 0.02, 3.5)], 0.22, mat=wood, verts=12)

    # Five thick branches leaving the trunk top, reaching out under the
    # canopy so they are visible from below.
    ends = [(1.25, 0.5, 3.05), (-1.15, -0.6, 3.0), (0.25, 1.3, 3.1),
            (-0.75, 0.95, 3.0), (0.9, -1.0, 3.0)]
    for i, e in enumerate(ends):
        k.pipe(f"branch_{i}", [(0.02 * (i - 2), 0.04, 2.85 + 0.12 * (i % 2)), e],
               0.09 + 0.015 * (i % 3), mat=wood, verts=10)

    # Canopy: 18 small overlapping foam clumps in rings, wide and flat
    # topped. Underside near z 3, top near z 4.8, about 4.6 m across.
    rnd = random.Random(7)
    clumps = []
    for i in range(8):  # outer ring: the wide spread
        a = i * math.tau / 8 + 0.2
        clumps.append((1.5 * math.cos(a), 1.5 * math.sin(a),
                       3.6 + rnd.uniform(-0.05, 0.1), rnd.uniform(0.75, 0.9)))
    for i in range(6):  # middle ring
        a = i * math.tau / 6 + 0.7
        clumps.append((0.95 * math.cos(a), 0.95 * math.sin(a),
                       3.9 + rnd.uniform(-0.1, 0.15), rnd.uniform(0.6, 0.8)))
    for i in range(4):  # inner crown, a little higher for the flat top
        a = i * math.tau / 4 + 1.1
        clumps.append((0.35 * math.cos(a), 0.35 * math.sin(a),
                       4.3 + rnd.uniform(0, 0.15), rnd.uniform(0.55, 0.7)))
    for i, (cx, cy, cz, cr) in enumerate(clumps):
        k.sphere(f"clump_{i}", cr, at=(cx, cy, cz),
                 mat=blossom[i % 3], scale=(1, 1, 0.65), segments=12)

    # Fallen petals as flat patches: some on the soil, some on the ground
    # outside the edging, all within 2.5 m of the trunk.
    petals = [(0.55, 0.35, 0.26), (-0.6, -0.25, 0.22), (0.15, -0.7, 0.30),
              (-0.3, 0.6, 0.24), (1.9, 0.6, 0.28), (-1.7, -1.2, 0.25), (0.8, 2.0, 0.22)]
    for i, (px, py, pr) in enumerate(petals):
        # Petals inside the edging rest on the soil top (z 0.14), others on z 0.
        on_soil = math.hypot(px, py) < 1.30
        pz = (0.14 if on_soil else 0.0) + pr * 0.10
        k.sphere(f"petal_{i}", pr, at=(px, py, pz), mat=blossom[i % 3],
                 scale=(1.3, 1.0, 0.10), segments=8)
