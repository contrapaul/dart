"""Brick pile: a heap of giant plain building blocks (cuboids, cylinders, arches,
triangles) in mixed toy colours. No studs. Front is +Y.

Layout plan (centre x, y, z; full sizes), all resting on z 0 or on the piece below:
  bottom layer (top at z 0.30):
    b_red1    box 0.95 x 0.55 x 0.30 @ (-0.50, -0.45, 0.15)
    b_teal1   box 0.80 x 0.55 x 0.30 @ ( 0.55, -0.55, 0.15)
    c_orange1 cyl r0.16 h0.70 along X @ (-0.15, 0.05, 0.16)
    b_purple1 box 0.60 x 0.50 x 0.30 @ (-0.65, 0.50, 0.15)
    arch_red  box 0.60 x 0.35 x 0.50 @ ( 0.60, 0.50, 0.25), round hole along Y
    tri_teal  prism base 0.55 h 0.40 depth 0.35 @ (-0.05, 0.55, 0)
    b_orange3 box 0.34 x 0.30 x 0.20 @ (-0.88, 0.00, 0.10)  (small, on the ground)
  middle layer (bottom z 0.30, top z 0.56):
    b_orange2 box 0.75 x 0.50 x 0.26 @ (-0.40, -0.25, 0.43)  on b_red1
    b_teal2   box 0.65 x 0.50 x 0.26 @ ( 0.40, -0.25, 0.43)  on b_teal1
    b_purple3 box 0.30 x 0.30 x 0.20 @ ( 0.83, -0.65, 0.40)  on b_teal1
  top layer:
    c_red2    cyl r0.13 h0.50 along X @ ( 0.60, 0.50, 0.63)  on arch_red top (z 0.50)
    b_purple2 box 0.60 x 0.45 x 0.24 @ (-0.35, -0.15, 0.68)  on b_orange2 (z 0.56)
    tri_orange prism base 0.45 h 0.24 depth 0.30 @ (0.35, -0.10, 0.56) on b_teal2
"""


def build(k):
    B = 0.03  # toy bevel on box edges
    orange = k.mat("orange", k.ORANGE, "plastic")
    red = k.mat("red", k.RED, "plastic")
    teal = k.mat("teal", k.TEAL, "plastic")
    purple = k.mat("purple", k.PURPLE, "plastic")

    # ---- bottom layer, sitting on z 0 ----
    k.box("b_red1", (0.95, 0.55, 0.30), at=(-0.50, -0.45, 0.15), mat=red, bevel=B)
    k.box("b_teal1", (0.80, 0.55, 0.30), at=(0.55, -0.55, 0.15), mat=teal, bevel=B)
    k.cyl("c_orange1", 0.16, 0.70, at=(-0.15, 0.05, 0.16), rot=(0, 90, 0), mat=orange, verts=16, bevel=0.02)
    k.box("b_purple1", (0.60, 0.50, 0.30), at=(-0.65, 0.50, 0.15), mat=purple, bevel=B)
    k.box("b_orange3", (0.34, 0.30, 0.20), at=(-0.88, 0.00, 0.10), mat=orange, bevel=0.02)

    # arch block at the front right: a box with a round hole cut through it along Y
    arch = k.box("arch_red", (0.60, 0.35, 0.50), at=(0.60, 0.50, 0.25), mat=red, bevel=0.02)
    hole = k.cyl("arch_hole", 0.17, 0.50, at=(0.60, 0.50, 0.0), rot=(90, 0, 0), mat=red, verts=16)
    k.cut(arch, hole)

    # triangle block at the front middle: triangular face toward +Y
    k.prism("tri_teal", [(-0.275, 0), (0.275, 0), (0, 0.40)], 0.35, at=(-0.05, 0.55, 0), mat=teal, bevel=0.02)

    # ---- middle layer, resting on the bottom layer ----
    k.box("b_orange2", (0.75, 0.50, 0.26), at=(-0.40, -0.25, 0.43), mat=orange, bevel=B)
    k.box("b_teal2", (0.65, 0.50, 0.26), at=(0.40, -0.25, 0.43), mat=teal, bevel=B)
    k.box("b_purple3", (0.30, 0.30, 0.20), at=(0.83, -0.65, 0.40), mat=purple, bevel=0.02)

    # ---- top layer ----
    k.cyl("c_red2", 0.13, 0.50, at=(0.60, 0.50, 0.63), rot=(0, 90, 0), mat=red, verts=16, bevel=0.02)
    k.box("b_purple2", (0.60, 0.45, 0.24), at=(-0.35, -0.15, 0.68), mat=purple, bevel=B)
    k.prism("tri_orange", [(-0.225, 0), (0.225, 0), (0, 0.24)], 0.30, at=(0.35, -0.10, 0.56), mat=orange, bevel=0.02)