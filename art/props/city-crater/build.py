"""Road crater: a broken ring of tilted asphalt slabs around a shallow dip
with a solid dirt floor, purple foam bubbling up in the middle.
City invasion look."""
import math
import random


def build(k):
    rnd = random.Random(7)
    road = k.mat("road", k.ASPHALT, "concrete")
    dirt = k.mat("dirt", k.DIRT, "dirt")
    foam = k.mat("foam", k.PURPLE, "foam")
    lime = k.mat("lime", k.LIME, "foam")
    cream = k.mat("cream", k.CREAM, "plastic")

    # Road plate: a shallow dish, rim of the road at 0.30, crater floor near 0.09.
    prof = [(0, 0), (3.0, 0), (3.0, 0.30), (2.4, 0.28), (1.6, 0.14), (0.8, 0.10), (0, 0.09)]
    k.lathe("road", prof, at=(0, 0, 0), mat=road, verts=32)

    # Solid dirt disc filling the crater floor, about 3 m across, 0.12 m high.
    k.sphere("dirt", 1.5, at=(0, 0, 0.10), mat=dirt, scale=(1, 1, 0.04), segments=24)

    # Broken asphalt slabs in a ring of radius 2.2, tilted up toward the outside.
    n = 12
    slab0 = None
    for i in range(n):
        a = i * 360 / n + rnd.uniform(-4, 4)
        ar = math.radians(a)
        L = rnd.uniform(1.0, 1.2)
        t = rnd.uniform(25, 45)
        st, ct = math.sin(math.radians(t)), math.cos(math.radians(t))
        zc = (0.62 + rnd.uniform(0, 0.22)) - 0.4 * st - 0.09 * ct
        at = (2.2 * math.cos(ar), 2.2 * math.sin(ar), zc)
        ob = k.box(f"slab{i}", (L, 0.8, 0.18), at=at, rot=(t, 0, a), mat=road, bevel=0.02)
        # Some slabs carry a cream lane-line stripe on the top face.
        if i % 3 == 0:
            nx, ny, nz = st * math.sin(ar), -st * math.cos(ar), ct
            k.box(f"stripe{i}", (L * 0.7, 0.12, 0.03),
                  at=(at[0] + nx * 0.105, at[1] + ny * 0.105, at[2] + nz * 0.105),
                  rot=(t, 0, a), mat=cream, bevel=0.005)

    # Rubble: a heap on the rim and a smaller pile just outside it.
    k.rubble("rubbleA", (1.4, 1.0, 0.45), at=(2.15, -1.1, 0.28), mat="road", seed=2, count=6)
    k.rubble("rubbleB", (1.1, 0.9, 0.4), at=(-2.35, 1.4, 0.24), mat="road", seed=5, count=5)

    # Foam bubbling up out of the crater floor, two lime bubbles with it.
    k.foam_growth("foam", (1.8, 1.8, 1.0), at=(0, 0, 0.08), mat=foam, seed=3, count=8)
    k.sphere("bubble0", 0.2, at=(0.45, -0.25, 0.72), mat=lime, segments=8)
    k.sphere("bubble1", 0.16, at=(-0.5, 0.35, 0.68), mat=lime, segments=8)
