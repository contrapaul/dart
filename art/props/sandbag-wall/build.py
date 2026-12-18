"""Sandbag wall: stacked rows of chunky pillow-shaped sandbags in khaki fabric.

Per REVIEW.md round 1: bags are bevelled boxes (pillows), not balls, packed
tight in staggered rows; every third bag is a darker shade; end bags on the
outer ends get a tied tuft.
"""
import math
import random


def build(k):
    bag = k.mat("sandbag", "#c8b27a", "fabric", scale=1.5)
    bag_d = k.mat("sandbag_dark", "#b09a64", "fabric", scale=1.5)

    rng = random.Random(11)
    # Row z centres: 0.2 m layers squashed 0.02 onto the one below, so each
    # row sits 0.18 above the previous; the top bag (centre 1.0) reaches 1.1 m.
    row_z = [0.10, 0.28, 0.46, 0.64, 0.82, 1.00]
    n = 0
    for zi, z in enumerate(row_z):
        odd = zi % 2 == 1
        xs = [-0.61, -0.01, 0.59] if odd else [-0.90, -0.30, 0.30, 0.90]
        for xi, x in enumerate(xs):
            rz = rng.uniform(-4, 4)
            m = bag_d if n % 3 == 2 else bag
            k.box(f"bag{zi}_{xi}", (0.58, 0.32, 0.20), at=(x, -0.17, z),
                  rot=(0, 0, rz), mat=m, bevel=0.08, segments=2)
            k.box(f"bag{zi}_{xi}b", (0.58, 0.32, 0.20), at=(x, 0.17, z),
                  rot=(0, 0, -rz), mat=bag if n % 3 == 2 else bag_d,
                  bevel=0.08, segments=2)
            n += 1
        # Tied tuft on the outward end of each end bag, outer ends only.
        for xi, x in ((0, xs[0]), (-1, xs[-1])):
            s = -1 if xi == 0 else 1
            a = math.radians(rng.uniform(-4, 4))
            tx = x + s * 0.24 * math.cos(a)
            ty = -0.17 + s * 0.24 * math.sin(a)
            k.sphere(f"tuft{zi}_{xi}", 0.05, at=(tx, ty, z),
                     mat=bag_d, scale=(0.9, 0.85, 0.85), segments=4)
            tx2 = x + s * 0.24 * math.cos(a)
            ty2 = 0.17 + s * 0.24 * math.sin(a)
            k.sphere(f"tuft{zi}_{xi}b", 0.05, at=(tx2, ty2, z),
                     mat=bag, scale=(0.9, 0.85, 0.85), segments=4)
