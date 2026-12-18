"""Road section: 8 by 8 m of two-lane asphalt, cream paint, a drain grate and a manhole."""

import math


def build(k):
    asphalt = k.mat("asphalt", k.ASPHALT, "concrete", scale=0.6)
    cream = k.mat("cream", k.CREAM, "plastic")
    steel = k.mat("steel", k.STEEL, "metal", wear=0.4)
    dark = k.mat("dark", k.INK, "plastic")
    # The slab, 0.19 m so the paint sits on top and the whole road is 0.20 m.
    slab = k.box("slab", (8, 8, 0.19), at=(0, 0, 0.095), mat=asphalt, bevel=0.02)
    # Dashed centre line running along Y, five dashes with 0.5 m gaps.
    for i in range(5):
        k.box(f"dash{i}", (0.15, 1.1, 0.03), at=(0, -3.2 + i * 1.6, 0.185), mat=cream)
    # Solid edge lines near both sides.
    for s in (-1, 1):
        k.box(f"edge{s}", (0.12, 7.6, 0.03), at=(s * 3.6, 0, 0.185), mat=cream)
    # Drain grate: a recess cut into the slab, then a steel rim, bars and a dark floor.
    gx, gy = 2.9, 1.2
    hole = k.box("hole", (0.66, 0.46, 0.12), at=(gx, gy, 0.16))
    k.cut(slab, hole)
    k.box("grate_dark", (0.6, 0.4, 0.04), at=(gx, gy, 0.12), mat=dark)
    for s in (-1, 1):
        k.box(f"rim_y{s}", (0.66, 0.06, 0.1), at=(gx, gy + s * 0.2, 0.15), mat=steel)
        k.box(f"rim_x{s}", (0.06, 0.34, 0.1), at=(gx + s * 0.3, gy, 0.15), mat=steel)
    for i, dx in enumerate((-0.15, 0, 0.15)):
        k.box(f"bar{i}", (0.07, 0.34, 0.1), at=(gx + dx, gy, 0.15), mat=steel)
    # Manhole: a steel disc with four bolts, on the other side.
    mx, my = -2.9, -1.5
    k.cyl("manhole", 0.34, 0.04, at=(mx, my, 0.18), mat=steel, verts=20, bevel=0.005)
    for i in range(4):
        a = math.pi * (0.25 + i * 0.5)
        k.cyl(f"bolt{i}", 0.035, 0.03, at=(mx + 0.24 * math.cos(a), my + 0.24 * math.sin(a), 0.186),
              mat=steel, verts=8)
