"""Traffic light: a chunky teal pole on a concrete plinth, a long arm over the
road toward +Y, a wide three-lamp light box with half-tube hoods, and a small
pedestrian light on the pole."""


def build(k):
    base = k.mat("base", k.CONCRETE, "concrete")
    pole = k.mat("pole", k.TEAL, "painted")
    trim = k.mat("trim", k.TEAL_D, "painted")
    accent = k.mat("accent", k.ORANGE, "painted")
    body = k.mat("body", k.INK, "painted")
    steel = k.mat("steel", k.STEEL_D, "painted")
    g_lime = k.mat("g_lime", k.LIME, "glow", glow=2)
    g_orange = k.mat("g_orange", k.ORANGE, "glow", glow=2)
    g_red = k.mat("g_red", k.RED, "glow", glow=2)

    # Plinth and foot, bottom at z 0.
    k.box("plinth", (0.5, 0.5, 0.25), at=(0, 0, 0.125), mat=base, bevel=0.04)
    k.cyl("foot", 0.28, 0.22, at=(0, 0, 0.36), mat=base, verts=16, bevel=0.02)

    # The post: chunky lathe, r 0.145 at the bottom to r 0.10 at the top,
    # z 0.43 to 5.41.
    post_profile = [
        (0.0, 0.0), (0.145, 0.0), (0.140, 0.12), (0.130, 1.0), (0.120, 2.5),
        (0.110, 4.0), (0.100, 4.98), (0.0, 4.98),
    ]
    k.lathe("post", post_profile, at=(0, 0, 0.43), mat=pole, verts=16)
    # Flat cap on top, not a ball.
    k.cyl("cap", 0.12, 0.08, at=(0, 0, 5.45), mat=accent, verts=16, bevel=0.01)
    k.cyl("band", 0.155, 0.09, at=(0, 0, 0.62), mat=accent, verts=16, bevel=0.01)
    k.cyl("collar_low", 0.138, 0.06, at=(0, 0, 1.60), mat=trim, verts=16, bevel=0.01)
    k.cyl("collar_high", 0.118, 0.06, at=(0, 0, 3.90), mat=trim, verts=16, bevel=0.01)

    # The arm: up from the post top, curving over to the front (+Y), r 0.08.
    k.pipe("arm", [(0, 0, 5.10), (0, 0.45, 5.28), (0, 2.15, 5.32), (0, 3.57, 5.24)],
           0.08, mat=pole, verts=12)
    k.pipe("brace", [(0, 0.05, 4.55), (0, 2.15, 5.27)], 0.08, mat=pole,
           verts=10, joints=False)

    # Stub hanging the light box from the arm tip.
    k.cyl("stub", 0.07, 0.30, at=(0, 3.57, 5.09), mat=pole, verts=12)

    # The wide light box, front face toward +Y, dark steel back panel.
    k.box("box", (1.3, 0.4, 0.45), at=(0, 3.57, 4.72), mat=body, bevel=0.02)
    k.box("top_trim", (1.34, 0.44, 0.06), at=(0, 3.57, 4.96), mat=accent, bevel=0.01)
    k.box("back_panel", (1.1, 0.06, 0.36), at=(0, 3.35, 4.72), mat=steel, bevel=0.01)
    # Three lenses with half-tube hoods, green, orange, red from left to right.
    for x, m in ((-0.42, g_lime), (0.0, g_orange), (0.42, g_red)):
        k.cyl(f"lens{x:+.2f}", 0.14, 0.10, at=(x, 3.80, 4.72),
              rot=(90, 0, 0), mat=m, verts=16)
        hood = k.tube(f"hood{x:+.2f}", 0.18, 0.15, 0.32, at=(x, 3.80, 4.72),
                      rot=(0, 90, 0), mat=body, verts=16)
        k.cut(hood, k.box(f"hood_cut{x:+.2f}", (0.5, 0.6, 0.4), at=(x, 3.80, 4.52)))

    # A chunky pedestrian light on the pole front at z 2.5: dark box, two
    # lenses, visor.
    k.box("ped_box", (0.35, 0.30, 0.60), at=(0, 0.20, 2.5), mat=body, bevel=0.015)
    k.box("ped_visor", (0.39, 0.16, 0.04), at=(0, 0.30, 2.82), rot=(15, 0, 0),
          mat=accent, bevel=0.01)
    k.cyl("ped_lens_top", 0.09, 0.06, at=(0, 0.36, 2.64), rot=(90, 0, 0),
          mat=g_red, verts=12)
    k.cyl("ped_lens_bot", 0.09, 0.06, at=(0, 0.36, 2.36), rot=(90, 0, 0),
          mat=g_lime, verts=12)
