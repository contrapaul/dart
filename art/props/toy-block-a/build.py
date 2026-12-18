"""Giant toy block: a wooden cube with cream corner posts standing a
little proud of the faces, one coloured panel per visible face (red
front, teal right, lime back, purple left, orange top), and a raised
cream shape on each panel (star, circle, triangle, circle, star).
No letters, just shapes."""

import math


def build(k):
    wood = k.mat("wood", k.WOOD, "wood", colour2=k.WOOD_D, axis="Z")
    cream = k.mat("trim_cream", k.CREAM, "plastic")
    red = k.mat("face_red", k.RED, "plastic")
    teal = k.mat("face_teal", k.TEAL, "plastic")
    lime = k.mat("face_lime", k.LIME, "plastic")
    purple = k.mat("face_purple", k.PURPLE, "plastic")
    orange = k.mat("face_orange", k.ORANGE, "plastic")

    # The core: a 1.08 m cube with chunky rounded edges. With the panels
    # and shapes on top, the whole block reads as the 1.2 m catalogue size.
    C = 1.08
    H = C / 2  # 0.54
    k.box("core", (C, C, C), at=(0, 0, H), mat=wood, bevel=0.05)

    # Four cream corner posts, 0.02 m proud of the core faces and 0.02 m
    # above the top, so they read as corner trim and nothing is coplanar.
    P = 0.20
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"post{sx}{sy}", (P, P, C + 0.02),
                  at=(sx * (H - P / 2 + 0.02), sy * (H - P / 2 + 0.02), (C + 0.02) / 2),
                  mat=cream, bevel=0.04)

    # One panel per visible face, 0.70 m square, standing 0.04 m off the
    # core (outer face at 0.58), clear of the posts.
    W = 0.70
    k.box("panel_front", (W, 0.04, W), at=(0, H + 0.02, H), mat=red, bevel=0.015)
    k.box("panel_back", (W, 0.04, W), at=(0, -(H + 0.02), H), mat=lime, bevel=0.015)
    k.box("panel_right", (0.04, W, W), at=(H + 0.02, 0, H), mat=teal, bevel=0.015)
    k.box("panel_left", (0.04, W, W), at=(-(H + 0.02), 0, H), mat=purple, bevel=0.015)
    k.box("panel_top", (W, W, 0.04), at=(0, 0, C + 0.02), mat=orange, bevel=0.015)

    # A five point star outline in XZ, extruded along Y, centred on at.
    star = []
    for i in range(10):
        a = math.radians(90 + i * 36)
        r = 0.27 if i % 2 == 0 else 0.12
        star.append((r * math.cos(a), r * math.sin(a)))

    # Raised shapes, 0.05 m thick, standing on the panels (outer face at
    # 0.63 on the sides, 1.17 on top).
    k.prism("shape_front", star, 0.05, at=(0, H + 0.065, H), mat=cream, bevel=0.01)
    k.prism("shape_back", [(-0.24, -0.18), (0.24, -0.18), (0, 0.24)], 0.05,
            at=(0, -(H + 0.065), H), rot=(0, 0, 180), mat=cream, bevel=0.01)
    k.cyl("shape_right", 0.22, 0.05, at=(H + 0.065, 0, H), rot=(0, 90, 0),
          mat=cream, verts=16, bevel=0.01)
    k.cyl("shape_left", 0.22, 0.05, at=(-(H + 0.065), 0, H), rot=(0, 90, 0),
          mat=cream, verts=16, bevel=0.01)
    k.prism("shape_top", star, 0.05, at=(0, 0, C + 0.065), rot=(90, 0, 0),
            mat=cream, bevel=0.01)
