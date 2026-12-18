"""Game arcade, damaged: built on city-arcade. The upper right half of the
facade is broken open with the glowing panels dark, the billboard is bent
25 degrees forward and 10 degrees sideways over the front roof edge with one
leg dropped, dark purple foam bursts out of the hole and spills down to the
entrance, cabinets lie knocked over, rubble at the facade, a broken back
window."""
import math


def build(k):
    p = k.base("city-arcade")
    W, D, TOP = 9.7, 8.7, 5.5
    X, Y = W / 2, D / 2
    foam_d = k.mat("foam_d", k.PURPLE_D, "foam")
    foam_lime = k.mat("foam_lime", k.LIME, "foam")

    # Break the upper right half of the facade open: a ragged hole in the
    # wall and the band (rock cutters, detail 2, give jagged edges), plus a
    # notch out of the roof's front right corner.
    hole = (2.7, 3.6, 4.3)
    k.cut(p["walls"], k.rock("wall_break", (3.5, 2.5, 3.0), at=hole, seed=4, rough=0.4, detail=2))
    k.cut(p["band"], k.rock("band_break", (3.5, 2.5, 3.0), at=hole, seed=4, rough=0.4, detail=2))
    k.cut(p["roof"], k.rock("roof_break", (3.4, 2.6, 1.4), at=(3.0, 4.0, 5.65), seed=6, rough=0.4, detail=2))

    # Damage on the right side too, so it reads from every side.
    k.cut(p["walls"], k.rock("side_break", (1.6, 2.2, 1.8), at=(X, -1.0, 4.6), seed=8, rough=0.4, detail=2))
    k.cut(p["tealb1"], k.rock("tealb_cut", (1.6, 2.2, 1.8), at=(X, -1.0, 4.6), seed=8, rough=0.4, detail=2))

    # Gone: the glowing shapes on the right half of the facade (the dark
    # backings stay), the entrance ceiling light, some marquee bulbs, and the
    # upper back window's glass. The billboard is rebuilt bent below.
    gone = ("fp3", "fp4", "fp8", "fp9", "eg_ceil",
            "bulbT-4", "bulbT-3", "bulbJ-10", "bulbJ-11", "bw_g4.4")
    for name in list(p):
        if name in gone or name.startswith(("bbl", "bbr", "bb_face", "bb_s")):
            k.drop(p[name])

    # Two cabinets knocked over in the entrance, lying on their sides.
    k.drop(p["cab12"])
    k.drop(p["cab12s"])
    k.drop(p["cab13"])
    k.drop(p["cab13s"])
    k.box("cab12down", (0.7, 0.7, 1.7), at=(0.8, 3.55, 0.85), rot=(80, 0, 20), mat="cab0", bevel=0.03)
    k.box("cab13down", (0.7, 0.7, 1.7), at=(2.2, 3.2, 0.85), rot=(80, 0, -25), mat="cab1", bevel=0.03)

    # Foam bursting out of the hole, in dark purple so it shows against the
    # lilac walls: a mass in the hole, lime bubbles on top, a spill down the
    # front wall to the entrance, a spread across the entrance floor, foam at
    # the side hole, and a small growth in the broken back window.
    k.foam_growth("growth", (3.4, 2.6, 3.0), at=(2.6, 3.9, 2.9), mat=foam_d, seed=3, count=11)
    k.foam_growth("lime", (1.8, 1.4, 0.9), at=(2.6, 3.9, 5.0), mat=foam_lime, seed=11, count=4)
    k.foam_growth("spill", (2.0, 1.6, 3.5), at=(2.6, 4.6, 0.0), mat=foam_d, seed=9, count=7)
    k.foam_growth("spread", (5.0, 2.0, 0.6), at=(0.4, 3.2, 0.38), mat=foam_d, seed=10, count=8)
    k.foam_growth("side_foam", (1.4, 1.0, 1.4), at=(5.05, -1.0, 3.6), mat=foam_d, seed=14, count=4)
    k.foam_growth("back_growth", (1.2, 0.7, 1.0), at=(-1.6, -4.5, 3.9), mat=foam_d, seed=21, count=4)

    # Rubble from the broken facade, in the wall material.
    k.rubble("rubble", (4.5, 1.4, 0.9), at=(1.8, 4.3, 0.0), mat="wall", seed=2, count=7)

    # The billboard, bent and leaning: board and frame rotated 25 degrees
    # forward and 10 degrees sideways about the front bottom edge on the
    # roof (0, 4.15, 5.8), so the face hangs over the front roof edge.
    a = math.radians(-25)
    b = math.radians(10)
    ca, sa = math.cos(a), math.sin(a)
    cb, sb = math.cos(b), math.sin(b)

    def T(pt):
        x, y, z = pt[0], pt[1] - 4.15, pt[2] - 5.8
        y1 = y * ca - z * sa
        z1 = y * sa + z * ca
        return (x * cb - y1 * sb, x * sb + y1 * cb + 4.15, z1 + 5.8)

    for s in (-1, 1):
        c = T((s * 3.3, 4.15, 6.9))
        k.box(f"bbl{s}f", (0.14, 0.14, 2.2), at=c, rot=(-25, 0, 10), mat="steel", bevel=0.01)
    # One leg dropped: broken short and bent on the roof, the other gone.
    k.box("bbl_drop", (0.14, 0.14, 1.2), at=(3.3, 2.1, 6.05), rot=(-50, 0, 10), mat="steel", bevel=0.01)
    c = T((0, 4.28, 6.9))
    k.box("bb_face", (7.0, 0.12, 2.2), at=c, rot=(-25, 0, 10), mat="dark", bevel=0.02)

    def star_pts(r1, r2):
        return [((r1 if i % 2 == 0 else r2) * math.cos(math.pi / 2 + i * math.pi / 5),
                 (r1 if i % 2 == 0 else r2) * math.sin(math.pi / 2 + i * math.pi / 5))
                for i in range(10)]

    shapes = (("star", k.PURPLE_D), ("circle", k.CORE), ("diamond", k.LIME),
              ("circle", k.ORANGE), ("star", k.TEAL))
    for j, (x, (kind, col)) in enumerate(zip((-2.4, -1.2, 0.0, 1.2, 2.4), shapes)):
        gmj = k.mat(f"bbglow{j}", col, "glow", glow=2)
        c = T((x, 4.40, 6.9))
        if kind == "star":
            k.prism(f"bb_s{j}", star_pts(0.51, 0.225), 0.12, at=c, rot=(-25, 0, 10), mat=gmj)
        elif kind == "circle":
            k.cyl(f"bb_s{j}", 0.45, 0.12, at=c, rot=(65, 0, 10), mat=gmj, verts=12)
        else:
            k.box(f"bb_s{j}", (0.78, 0.12, 0.78), at=c, rot=(-25, 45, 10), mat=gmj, bevel=0.02)
