"""Toy robot statue: a friendly blocky wind-up toy robot, 1.2 x 0.8 x 2.4 m.

Front faces +Y. The wind-up key hangs off the back at -Y.
"""


def build(k):
    teal = k.mat("teal", k.TEAL, "plastic")
    orange = k.mat("orange", k.ORANGE, "plastic")
    orange_d = k.mat("orange_d", k.ORANGE_D, "plastic", wear=0.4)
    steel = k.mat("steel", k.STEEL, "metal")
    dark = k.mat("dark", k.CHARCOAL, "plastic")
    white = k.mat("white", k.WHITE, "plastic")

    # Feet and legs.
    for s in (-1, 1):
        k.box(f"foot{s}", (0.38, 0.5, 0.22), at=(s * 0.27, 0.02, 0.11), mat=orange, bevel=0.03)
        k.box(f"leg{s}", (0.3, 0.34, 0.5), at=(s * 0.27, 0, 0.47), mat=orange_d, bevel=0.03)

    # Body with a belt band and a chest panel with two dials.
    k.box("body", (0.84, 0.5, 1.03), at=(0, 0, 1.235), mat=teal, bevel=0.04)
    k.box("belt", (0.88, 0.54, 0.1), at=(0, 0, 0.8), mat=orange_d, bevel=0.02)
    k.box("chest", (0.52, 0.06, 0.42), at=(0, 0.27, 1.32), mat=orange, bevel=0.02)
    for s in (-1, 1):
        k.cyl(f"dial{s}", 0.06, 0.04, at=(s * 0.13, 0.315, 1.38), rot=(90, 0, 0), mat=steel, verts=16)
        k.cyl(f"knob{s}", 0.025, 0.03, at=(s * 0.13, 0.34, 1.38), rot=(90, 0, 0), mat=orange_d, verts=12)

    # Tube arms with ball shoulders and ball hands.
    for s in (-1, 1):
        k.sphere(f"shoulder{s}", 0.14, at=(s * 0.46, 0, 1.6), mat=orange, segments=12)
        k.cyl(f"arm{s}", 0.09, 0.55, at=(s * 0.46, 0, 1.24), mat=steel, verts=16)
        k.sphere(f"hand{s}", 0.115, at=(s * 0.46, 0, 0.92), mat=orange, segments=12)

    # Neck and box head.
    k.cyl("neck", 0.11, 0.14, at=(0, 0, 1.8), mat=steel, verts=16)
    k.box("head", (0.62, 0.46, 0.46), at=(0, 0, 2.09), mat=orange, bevel=0.04)
    k.box("cap", (0.4, 0.3, 0.08), at=(0, 0, 2.36), mat=teal, bevel=0.02)

    # Round eyes with pupils and a mouth, on the +Y face.
    for s in (-1, 1):
        k.cyl(f"eye{s}", 0.085, 0.05, at=(s * 0.15, 0.245, 2.13), rot=(90, 0, 0), mat=white, verts=16)
        k.cyl(f"pupil{s}", 0.035, 0.02, at=(s * 0.15, 0.275, 2.13), rot=(90, 0, 0), mat=dark, verts=12)
    k.box("mouth", (0.3, 0.04, 0.07), at=(0, 0.24, 1.96), mat=dark, bevel=0.01)

    # Ear caps on the sides of the head.
    for s in (-1, 1):
        k.cyl(f"ear{s}", 0.075, 0.07, at=(s * 0.33, 0, 2.09), rot=(0, 90, 0), mat=steel, verts=16)

    # Back panel and the wind-up key, off the -Y face.
    k.box("backpanel", (0.5, 0.05, 0.6), at=(0, -0.27, 1.25), mat=orange_d, bevel=0.02)
    k.cyl("collar", 0.08, 0.06, at=(0, -0.3, 1.25), rot=(90, 0, 0), mat=steel, verts=16)
    k.cyl("shaft", 0.045, 0.18, at=(0, -0.385, 1.25), rot=(90, 0, 0), mat=steel, verts=12)
    k.torus("keyring", 0.11, 0.035, at=(0, -0.44, 1.25), rot=(90, 0, 0), mat=steel)
