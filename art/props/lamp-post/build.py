"""Lamp post: a tapered teal pole on a two-step concrete plinth, an arm curving
to the front (+Y), and an orange shade with a cream rim and a glowing disc under it."""


def build(k):
    base = k.mat("base", k.CONCRETE, "concrete")
    pole = k.mat("pole", k.TEAL, "painted")
    trim = k.mat("trim", k.TEAL_D, "painted")
    shade = k.mat("shade", k.ORANGE, "painted")
    rim = k.mat("rim", k.CREAM, "plastic")
    bulb = k.mat("bulb", k.CORE, "glow", glow=3)

    # Two-step concrete plinth, bottom at z 0: square block, then a round foot.
    k.box("plinth", (0.45, 0.45, 0.25), at=(0, 0, 0.125), mat=base, bevel=0.04)
    k.cyl("foot", 0.30, 0.20, at=(0, 0, 0.35), mat=base, verts=24, bevel=0.02)

    # The post: a lathe tapering from r 0.1 at the bottom to r 0.065 at the top
    # (z 0.45 to 3.95), gently concave so the collar rings stand proud of it.
    post_profile = [
        (0.0, 0.0), (0.100, 0.0), (0.098, 0.10), (0.089, 0.34), (0.0815, 0.54),
        (0.080, 0.66), (0.0785, 1.00), (0.076, 1.55), (0.074, 2.20), (0.0725, 2.80),
        (0.069, 3.25), (0.065, 3.50), (0.0, 3.50),
    ]
    k.lathe("post", post_profile, at=(0, 0, 0.45), mat=pole, verts=16)

    # Two decorative collar rings at z 1.0 and z 3.2.
    k.cyl("collar_low", 0.09, 0.06, at=(0, 0, 1.0), mat=trim, verts=16, bevel=0.01)
    k.cyl("collar_high", 0.09, 0.06, at=(0, 0, 3.2), mat=trim, verts=16, bevel=0.01)

    # Small access door panel on the post's front (+Y) at z 0.8.
    k.box("door_panel", (0.12, 0.02, 0.30), at=(0, 0.095, 0.8), mat=trim, bevel=0.008)

    # The arm: up from the post top, curving over to the front (+Y), r 0.05.
    k.pipe("arm", [(0, 0, 3.90), (0, 0, 4.32), (0, 0.45, 4.45), (0, 0.78, 4.40)],
           0.05, mat=pole, verts=12)
    # A small brace from the post up to the arm underside.
    k.pipe("brace", [(0, 0.04, 3.45), (0, 0.30, 4.37)], 0.035, mat=pole,
           verts=10, joints=False)

    # Lamp head at the arm tip, on the +Y side: stub, orange shade, cream rim,
    # and a glowing disc underneath.
    k.cyl("stub", 0.05, 0.16, at=(0, 0.78, 4.35), mat=pole, verts=12)
    k.lathe("shade", [(0.0, 0.0), (0.28, 0.0), (0.12, 0.18), (0.0, 0.18)],
            at=(0, 0.78, 4.10), mat=shade, verts=24)
    k.torus("rim", 0.30, 0.035, at=(0, 0.78, 4.10), mat=rim, major=20, minor=8)
    k.cyl("bulb_disc", 0.22, 0.05, at=(0, 0.78, 4.085), mat=bulb, verts=24)
