"""Planet ground slab: 4 x 4 x 0.5 m plum rock, top at z 0.5.

Flat dark rock lumps on the top and thin glowing lime cracks set flush
with the top, so the slab tiles exactly on the grid.
"""

import math


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    rock_d = k.mat("rock_d", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    crack = k.mat("crack", k.SLUDGE, "glow", glow=2)

    k.box("slab", (4.0, 4.0, 0.5), at=(0, 0, 0.25), mat=rock, bevel=0.04)

    # Flat rock lumps on the top, sunk to the top face. Centres are at
    # least 0.3 m plus half the lump width in from the edges.
    for i, (x, y, w, d, h, seed) in enumerate((
            (-1.15, -1.05, 1.0, 0.8, 0.10, 3),
            (1.15, -1.15, 0.9, 0.9, 0.09, 7),
            (-1.25, 1.10, 0.8, 0.9, 0.11, 11),
            (1.20, 1.05, 1.1, 0.8, 0.10, 15),
            (0.0, 0.0, 0.6, 0.7, 0.08, 21),
            (0.95, 0.35, 0.5, 0.6, 0.06, 27))):
        k.rock(f"lump{i}", (w, d, h), at=(x, y, 0.50), mat=rock_d,
               seed=seed, rough=0.3, detail=1)

    def zigzag(name, start, segs, branch=None):
        """Draw a crack as boxes joined end to end. segs are (length, angle)."""
        x, y = start
        joints = [(x, y)]
        for j, (length, ang) in enumerate(segs):
            nx = x + length * math.cos(math.radians(ang))
            ny = y + length * math.sin(math.radians(ang))
            k.box(f"{name}{j}", (length + 0.04, 0.04, 0.03),
                  at=((x + nx) / 2, (y + ny) / 2, 0.485),
                  rot=(0, 0, ang), mat=crack, bevel=0.005)
            x, y = nx, ny
            joints.append((x, y))
        if branch is not None:
            bx, by = joints[branch[0]]
            for j, (length, ang) in enumerate(branch[1]):
                nx = bx + length * math.cos(math.radians(ang))
                ny = by + length * math.sin(math.radians(ang))
                k.box(f"{name}b{j}", (length + 0.04, 0.04, 0.03),
                      at=((bx + nx) / 2, (by + ny) / 2, 0.485),
                      rot=(0, 0, ang), mat=crack, bevel=0.005)
                bx, by = nx, ny

    # Three zigzag cracks, kept at least 0.4 m in from the edges, with
    # one branch off the first crack.
    zigzag("crackA", (-1.35, -1.25),
           [(0.7, 20), (0.6, 55), (0.7, 15), (0.6, 60)],
           branch=(2, [(0.5, -30), (0.5, 5)]))
    zigzag("crackB", (1.40, -1.20),
           [(0.6, 160), (0.6, 115), (0.6, 165)])
    zigzag("crackC", (-1.25, 1.30),
           [(0.6, -25), (0.6, 25), (0.6, -15)])
