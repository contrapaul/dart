"""Cliff corner: the outside corner for the Cliff wall, 4 x 4 x 6 m, Planet
ground group. A solid rock core with two faces of overlapping rock blocks
at small random angles, one facing +Y and one facing +X, meeting at the
corner, sliced flat at the open ends and the top. Same blocks, shades and
ledge row as planet-cliff-4m. A glowing fissure on the +Y face.
Written by Claude after Glimmer's round 1 (straight slabs, PLANET-01).
"""
import random

S, H = 4.0, 6.0


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    dark = k.mat("dark", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    light = k.mat("light", k.PL_ROCK_L, "rock", colour2=k.PL_ROCK)
    glow = k.mat("glow", k.SLUDGE, "glow", glow=2.5)
    rnd = random.Random(9)

    # The core fills the quarter behind both faces.
    k.box("core", (3.0, 3.0, H), at=(-0.5, -0.5, H / 2), mat=dark, bevel=0.04)
    FX = -0.9
    k.box("fissure", (0.35, 0.3, 4.4), at=(FX, 1.1, 2.3), mat=glow)
    blocks = []
    for face in ("y", "x"):
        z, row = 0.0, 0
        while z < H:
            h = rnd.uniform(0.9, 1.4)
            u = -S / 2 - 0.3
            while u < S / 2 + 0.3:
                w = rnd.uniform(0.9, 1.5)
                cu = u + w / 2
                skip = face == "y" and z < 4.5 and abs(cu - FX) < w / 2 + 0.12
                if not skip:
                    d = rnd.uniform(0.9, 1.3) + (0.35 if row == 2 else 0.0)
                    out = 1.0 + d / 2 - 0.15 + rnd.uniform(-0.12, 0.12)
                    at = (cu, out, z + h / 2) if face == "y" else (out, -cu, z + h / 2)
                    size = (w + 0.1, d, h + 0.15) if face == "y" else (d, w + 0.1, h + 0.15)
                    m = (rock, dark, light)[rnd.randrange(3)]
                    blocks.append(k.box(f"block{face}{row}_{len(blocks)}", size, at=at,
                                        rot=(rnd.uniform(-7, 7), rnd.uniform(-6, 6), rnd.uniform(-8, 8)),
                                        mat=m, bevel=0.06))
                u += w
            z += h
            row += 1
    # Slice everything to the 4 x 4 m square and the 6 m top.
    for i, b in enumerate(blocks):
        if b.location.x < -S / 2 + 1.0:
            k.cut(b, k.box(f"cx{i}", (2.0, 9.0, 9.0), at=(-S / 2 - 1.0, 0, 3.0)))
        if b.location.y < -S / 2 + 1.0:
            k.cut(b, k.box(f"cy{i}", (9.0, 2.0, 9.0), at=(0, -S / 2 - 1.0, 3.0)))
        if b.location.x > S / 2 - 1.0:
            k.cut(b, k.box(f"cx2{i}", (2.0, 9.0, 9.0), at=(S / 2 + 1.0, 0, 3.0)))
        if b.location.y > S / 2 - 1.0:
            k.cut(b, k.box(f"cy2{i}", (9.0, 2.0, 9.0), at=(0, S / 2 + 1.0, 3.0)))
        if b.location.z > H - 1.2:
            k.cut(b, k.box(f"ct{i}", (9.0, 9.0, 2.0), at=(0, 0, H + 1.0)))
        if b.location.z < 0.8:
            k.cut(b, k.box(f"cb{i}", (9.0, 9.0, 2.0), at=(0, 0, -1.0)))
