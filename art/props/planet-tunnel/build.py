"""Tunnel entrance: an entrance into a rock face, Planet factory group,
7 x 4 x 6 m. A face of faceted plum rock blocks (the planet-cliff-4m method)
round a round-topped portal 4 m wide and 4.5 m high, clear to the floor and
2 m deep to a dark back. The portal is lined with a thick riveted gunmetal
frame with lime hazard stripes on its legs, and three lamps in a row on the
arch (a lamp either side of an opening reads as a face). Front at +Y.
Written by Claude after Glimmer's round 1 (a box with a slab top, PLANET-01).
"""
import math
import random

W, H, D = 7.0, 6.0, 4.0
OW, OH = 4.0, 4.5            # opening width and height
R = OW / 2                   # arch radius
SPRING = OH - R              # where the arch starts, 2.5 m


def in_opening(x, z, pad):
    if abs(x) > R + pad:
        return False
    if z < SPRING:
        return True
    return math.hypot(x, z - SPRING) < R + pad


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    dark = k.mat("dark", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    light = k.mat("light", k.PL_ROCK_L, "rock", colour2=k.PL_ROCK)
    metal = k.mat("metal", k.PL_METAL, "painted", wear=0.3)
    rivet = k.mat("rivet", k.PL_METAL_L, "metal")
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    inside = k.mat("inside", k.INK, "plastic")
    lamp = k.mat("lamp", k.SLUDGE, "glow", glow=2.5)
    rnd = random.Random(13)

    # The rock behind the face, with the passage cut through it.
    back = k.box("back", (W, D - 1.2, H), at=(0, -D / 2 + (D - 1.2) / 2, H / 2), mat=dark, bevel=0.04)
    k.cut(back, k.box("pass_box", (OW, 2.6, SPRING + 0.05), at=(0, 0.1, SPRING / 2)))
    k.cut(back, k.cyl("pass_arch", R, 2.6, at=(0, 0.1, SPRING), rot=(90, 0, 0), verts=32))
    # The dark back of the passage, 2 m in.
    k.box("inside_back", (OW, 0.1, OH), at=(0, -1.1, OH / 2), mat=inside)

    # Faceted blocks over the front, leaving the portal open.
    y0 = -D / 2 + (D - 1.2)
    blocks = []
    z, row = 0.0, 0
    while z < H:
        h = rnd.uniform(0.9, 1.4)
        x = -W / 2 - 0.3
        while x < W / 2 + 0.3:
            w = rnd.uniform(0.9, 1.4)
            cx, cz = x + w / 2, z + h / 2
            if not any(in_opening(cx + dx, cz + dz, 0.35) for dx in (-w / 2, 0, w / 2) for dz in (-h / 2, 0, h / 2)):
                d = rnd.uniform(0.8, 1.2)
                m = (rock, dark, light)[rnd.randrange(3)]
                blocks.append(k.box(f"block{row}_{len(blocks)}", (w + 0.1, d, h + 0.15),
                                    at=(cx, y0 + d / 2 - 0.2 + rnd.uniform(-0.1, 0.1), cz),
                                    rot=(rnd.uniform(-6, 6), rnd.uniform(-5, 5), rnd.uniform(-7, 7)), mat=m, bevel=0.06))
            x += w
        z += h
        row += 1
    for i, b in enumerate(blocks):
        if abs(b.location.x) > W / 2 - 1.0:
            s = 1 if b.location.x > 0 else -1
            k.cut(b, k.box(f"cx{i}", (2.0, 9.0, 9.0), at=(s * (W / 2 + 1.0), 0, 3.0)))
        if b.location.z > H - 1.2:
            k.cut(b, k.box(f"ct{i}", (12.0, 9.0, 2.0), at=(0, 0, H + 1.0)))
        if b.location.z < 0.8:
            k.cut(b, k.box(f"cb{i}", (12.0, 9.0, 2.0), at=(0, 0, -1.0)))

    # The portal frame: two legs and an arch of segments, riveted.
    fy = y0 + 0.45
    for s in (-1, 1):
        x = s * (R + 0.2)
        k.box(f"leg{s}", (0.4, 0.9, SPRING), at=(x, fy, SPRING / 2), mat=metal, bevel=0.04)
        k.box(f"leg_stripe{s}", (0.42, 0.92, 1.0), at=(x, fy, 0.6), mat=stripe, bevel=0.03)
        for z in (1.4, 2.1):
            k.cyl(f"rivet{s}_{z}", 0.05, 0.05, at=(x, fy + 0.46, z), rot=(90, 0, 0), mat=rivet, verts=8)
    n = 9
    for i in range(n):
        a0 = math.pi * i / n
        a1 = math.pi * (i + 1) / n
        am = (a0 + a1) / 2
        r = R + 0.2
        seg = 2 * r * math.sin((a1 - a0) / 2) + 0.06
        k.box(f"arch{i}", (seg, 0.9, 0.4), at=(r * math.cos(am), fy, SPRING + r * math.sin(am)),
              rot=(0, -math.degrees(am) + 90, 0), mat=metal, bevel=0.03)
    # Three lamps in a row on the arch's crown.
    for i, x in enumerate((-0.7, 0.0, 0.7)):
        zc = SPRING + math.sqrt(max((R + 0.2) ** 2 - x * x, 0))
        k.box(f"lamp{i}", (0.26, 0.2, 0.18), at=(x, fy + 0.5, zc + 0.05), mat=lamp, bevel=0.03)
