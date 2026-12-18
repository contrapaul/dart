"""City park slide: a chunky toy slide. Ladder up to a railed canopy platform,
a wide wavy slide running down toward +Y."""
import math


def build(k):
    teal = k.mat("teal", k.TEAL, "plastic")
    cream = k.mat("cream", k.CREAM, "plastic")
    orange = k.mat("orange", k.ORANGE, "plastic", wear=0.3)
    steel = k.mat("steel", k.STEEL_D, "metal")

    # Platform: deck top at 1.75 m on four legs, canopy roof above.
    k.box("deck", (1.7, 0.9, 0.12), at=(-1.5, -0.5, 1.69), mat=teal, bevel=0.03)
    for x in (-2.25, -0.75):
        for y in (-0.87, -0.13):
            k.cyl(f"leg{x}{y}", 0.09, 1.63, at=(x, y, 0.815), mat=steel, verts=12)
    # Ladder up the back (-Y) face, four rungs.
    for x in (-1.95, -1.05):
        k.box(f"laderrail{x}", (0.09, 0.09, 1.9), at=(x, -0.97, 0.95), mat=steel, bevel=0.015)
    for z in (0.4, 0.8, 1.2, 1.55):
        k.box(f"rung{z}", (1.0, 0.08, 0.08), at=(-1.5, -0.97, z), mat=cream, bevel=0.015)
    # Rails around the deck. Gaps where the ladder and the slide meet it.
    k.box("railL", (0.09, 0.9, 0.75), at=(-2.31, -0.5, 2.12), mat=cream, bevel=0.02)
    k.box("railR", (0.09, 0.9, 0.75), at=(-0.69, -0.5, 2.12), mat=cream, bevel=0.02)
    for x in (-2.15, -0.85):
        k.box(f"railB{x}", (0.4, 0.09, 0.75), at=(x, -0.945, 2.12), mat=cream, bevel=0.02)
    k.box("railF", (0.7, 0.09, 0.75), at=(-2.0, -0.095, 2.12), mat=cream, bevel=0.02)
    # Canopy on two posts, roof top at 2.8 m.
    for x in (-2.2, -0.8):
        k.box(f"canopypost{x}", (0.09, 0.09, 1.0), at=(x, -0.87, 2.25), mat=steel, bevel=0.015)
    k.box("roof", (2.0, 1.0, 0.1), at=(-1.5, -0.5, 2.75), mat=teal, bevel=0.03)

    # Wavy slide: four straight segments, each an orange bed with cream side walls.
    W = 1.05
    p = (-1.0, -0.15, 1.6)
    segs = [(30, 0.45, 0.42), (55, 0.5, 0.30), (75, 0.6, 0.40), (90, 0.75, 0.26)]
    for i, (a, h, d) in enumerate(segs):
        ar = math.radians(a)
        q = (p[0] + h * math.sin(ar), p[1] + h * math.cos(ar), p[2] - d)
        L = math.dist(p, q)
        mid = tuple((p[j] + q[j]) / 2 for j in range(3))
        rot = (-math.degrees(math.atan2(d, h)), 0, -a)
        k.box(f"bed{i}", (W, L + 0.06, 0.1), at=mid, rot=rot, mat=orange, bevel=0.02)
        ox, oy = math.cos(ar), -math.sin(ar)
        for s in (-1, 1):
            at = (mid[0] + s * (W / 2 + 0.04) * ox, mid[1] + s * (W / 2 + 0.04) * oy, mid[2] + 0.13)
            k.box(f"wall{i}{s}", (0.1, L + 0.06, 0.3), at=at, rot=rot, mat=cream, bevel=0.02)
        # A steel support post under the far end of each segment.
        if q[2] - 0.15 > 0.3:
            hgt = q[2] - 0.02
            k.cyl(f"sup{i}", 0.07, hgt, at=(q[0], q[1], hgt / 2), mat=steel, verts=12)
        p = q
    # Flat run-out at the bottom of the slide, on a small foot.
    k.box("exit", (0.7, W, 0.1), at=(p[0] + 0.3, p[1], p[2] - 0.05), mat=orange, bevel=0.02)
    k.box("exitfoot", (0.14, W * 0.8, 0.12), at=(p[0] + 0.62, p[1], 0.06), mat=steel, bevel=0.015)
