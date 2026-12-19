"""Cliff wall: a 4 m wide, 6 m high cliff face of plum rock for the edges of
a level, Planet ground group. The face is many overlapping rock blocks at
small random angles (flat facets read as cut rock; round lumps read as
pillows), in light and dark plum, with a ledge, sliced flat at the sides and
the top so pieces line up exactly 4 m apart. A glowing lime fissure runs up
the face between blocks. Front at +Y.
Written by Claude after Glimmer's round 1 (straight slabs, PLANET-01).
"""
import random

W, H = 4.0, 6.0


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    dark = k.mat("dark", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    light = k.mat("light", k.PL_ROCK_L, "rock", colour2=k.PL_ROCK)
    glow = k.mat("glow", k.SLUDGE, "glow", glow=2.5)
    rnd = random.Random(5)

    k.box("back", (W, 1.0, H), at=(0, -0.5, H / 2), mat=dark, bevel=0.04)
    # The fissure's glow, set back in the face; blocks leave a gap over it.
    FX = 0.55
    k.box("fissure", (0.35, 0.3, 4.6), at=(FX, 0.1, 2.4), mat=glow)
    blocks = []
    z = 0.0
    row = 0
    while z < H:
        h = rnd.uniform(0.9, 1.4)
        x = -W / 2 - 0.4
        while x < W / 2 + 0.4:
            w = rnd.uniform(0.9, 1.5)
            cx = x + w / 2
            # Leave the fissure open below 4.7 m.
            if not (z < 4.7 and abs(cx - FX) < w / 2 + 0.12):
                d = rnd.uniform(0.9, 1.3) + (0.35 if row == 2 else 0.0)  # row 2 sticks out: a ledge
                m = (rock, dark, light)[rnd.randrange(3)]
                b = k.box(f"block{row}_{len(blocks)}", (w + 0.1, d, h + 0.15),
                          at=(cx, d / 2 - 0.15 + rnd.uniform(-0.12, 0.12), z + h / 2),
                          rot=(rnd.uniform(-7, 7), rnd.uniform(-6, 6), rnd.uniform(-8, 8)), mat=m, bevel=0.06)
                blocks.append(b)
            x += w
        z += h
        row += 1
    for i, b in enumerate(blocks):
        lo_x = b.location.x - 1.0
        hi_x = b.location.x + 1.0
        if lo_x < -W / 2 + 0.2 or hi_x > W / 2 - 0.2:
            for s in (-1, 1):
                k.cut(b, k.box(f"cut{i}{s}", (2.0, 4.0, 9.0), at=(s * (W / 2 + 1.0), 0, 3.0)))
        if b.location.z > H - 1.2:
            k.cut(b, k.box(f"cut{i}t", (8.0, 4.0, 2.0), at=(0, 0, H + 1.0)))
        if b.location.z < 0.8:
            k.cut(b, k.box(f"cut{i}b", (8.0, 4.0, 2.0), at=(0, 0, -1.0)))
