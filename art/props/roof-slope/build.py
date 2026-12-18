"""Sloped roof section, 4.0 x 4.0 x 1.5 m, high at the back (-Y).
Concrete wedge body, corrugated steel sheet down the slope, orange ridge
cap and barge boards, teal gutter trough along the low (+Y) edge, steel
pilasters on the back face (wall-4m family)."""
import math


def build(k):
    W, D = 4.0, 4.0          # catalogue width and depth
    body_h = 1.4             # wedge height; the ridge cap brings the total to 1.5
    A = math.degrees(math.atan2(body_h, D))   # slope angle ~19.3 deg
    slope = math.hypot(D, body_h)             # slope length ~4.25 m
    ny, nz = math.sin(math.radians(A)), math.cos(math.radians(A))  # slope normal (0, ny, nz)

    wall = k.mat("wall", k.CONCRETE, "panel", colour2=k.CONCRETE_D)
    sheet = k.mat("sheet", k.STEEL, "painted", wear=0.3)
    ridge = k.mat("ridge", k.STEEL_L, "painted", wear=0.2)
    trim = k.mat("trim", k.ORANGE, "painted")
    gutter = k.mat("gutter", k.TEAL, "painted")

    # Body: a wedge, full height at the back (-Y), bottom at z 0.
    k.wedge("body", (W, D, body_h), at=(0, 0, body_h / 2), rot=(0, 0, 180), mat=wall, bevel=0.03)

    # Corrugated steel sheet lying on the slope.
    k.box("sheet", (W, slope - 0.06, 0.07), at=(0, 0.035 * ny, body_h / 2 + 0.035 * nz),
          rot=(-A, 0, 0), mat=sheet, bevel=0.01)

    # Corrugation ridges running down the slope.
    for i in range(9):
        x = -1.6 + 0.4 * i
        k.box(f"ridge{i}", (0.07, slope - 0.10, 0.06), at=(x, 0.085 * ny, body_h / 2 + 0.085 * nz),
              rot=(-A, 0, 0), mat=ridge, bevel=0.01)

    # Round ridge cap along the top edge.
    k.cyl("ridgecap", 0.1, W, at=(0, -D / 2 + 0.1, body_h), rot=(0, 90, 0), mat=trim, verts=16)

    # Barge boards down both sloped sides.
    for s in (-1, 1):
        k.box(f"barge{s}", (0.09, slope - 0.10, 0.14), at=(s * 1.955, 0.04 * ny, body_h / 2 + 0.04 * nz),
              rot=(-A, 0, 0), mat=trim, bevel=0.01)

    # Gutter trough along the low (+Y) edge, channel cut into the top.
    g = k.box("gutter", (W, 0.24, 0.24), at=(0, D / 2 - 0.12, 0.12), mat=gutter, bevel=0.02)
    c = k.box("guttercut", (W - 0.16, 0.16, 0.2), at=(0, D / 2 - 0.12, 0.19), mat=gutter)
    k.cut(g, c)

    # Steel pilasters on the back face.
    for x in (-1.85, 0.0, 1.85):
        k.box(f"pilaster{x:+.2f}", (0.18, 0.06, 1.34), at=(x, -D / 2 + 0.03, 0.67), mat=sheet, bevel=0.01)
