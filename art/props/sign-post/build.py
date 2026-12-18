"""Sign post: a teal post on a chunky concrete foot, with a round sign hung
in front of the pole on two brackets (orange rim, cream face, dark arrow
pointing right, steel back). Street set, matching the lamp-post family."""


def build(k):
    base = k.mat("base", k.CONCRETE, "concrete")
    post = k.mat("post", k.TEAL, "painted")
    accent = k.mat("accent", k.ORANGE, "painted")
    face = k.mat("face", k.CREAM, "plastic")
    back = k.mat("back", k.STEEL, "painted")
    ink = k.mat("ink", k.INK, "plastic")

    # Concrete foot, 0.3 x 0.3 x 0.15, bottom at z 0.
    k.box("foot", (0.3, 0.3, 0.15), at=(0, 0, 0.075), mat=base, bevel=0.03)

    # The post: tapering r 0.055 at the foot to r 0.04, top at z 2.35,
    # standing behind the sign (pole front face at y +0.04).
    post_profile = [
        (0.0, 0.0), (0.055, 0.0), (0.052, 0.3), (0.048, 0.9), (0.044, 1.5),
        (0.040, 2.0), (0.040, 2.2), (0.0, 2.2),
    ]
    k.lathe("post", post_profile, at=(0, 0, 0.15), mat=post, verts=16)

    # Cap on top of the post.
    k.cyl("cap", 0.05, 0.04, at=(0, 0, 2.37), mat=accent, verts=16, bevel=0.01)

    # Orange collars on the post: one low, one just below the sign.
    k.cyl("collar_low", 0.062, 0.05, at=(0, 0, 0.55), mat=accent, verts=16, bevel=0.01)
    k.cyl("collar_sign", 0.055, 0.05, at=(0, 0, 1.56), mat=accent, verts=16, bevel=0.01)

    # The sign: disc 0.7 across, 0.04 thick, back face at y 0.04 touching
    # the pole's front, centred at z 1.95. Steel body, cream face in front.
    k.cyl("disc_back", 0.35, 0.032, at=(0, 0.056, 1.95), rot=(90, 0, 0), mat=back, verts=24, bevel=0.01)
    k.cyl("disc_face", 0.335, 0.008, at=(0, 0.076, 1.95), rot=(90, 0, 0), mat=face, verts=24)

    # Orange rim ring around the disc edge, facing +Y.
    k.torus("rim", 0.35, 0.03, at=(0, 0.06, 1.95), rot=(90, 0, 0), mat=accent, major=20, minor=8)

    # A right-pointing arrow in dark ink, 0.01 proud of the cream face.
    arrow = [
        (-0.24, -0.06), (0.00, -0.06), (0.00, -0.15), (0.26, 0.00),
        (0.00, 0.15), (0.00, 0.06), (-0.24, 0.06),
    ]
    k.prism("arrow", arrow, 0.02, at=(0, 0.080, 1.95), mat=ink, bevel=0.005)

    # Two small brackets holding the sign to the pole, above and below centre.
    for s in (-1, 1):
        k.box(f"bracket{s}", (0.07, 0.10, 0.07), at=(0, 0.05, 1.95 + s * 0.26), mat=accent, bevel=0.01)
