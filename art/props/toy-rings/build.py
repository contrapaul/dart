"""Stacking rings: a giant toy ring stacker. Round base, post, five rings, ball on top."""


def build(k):
    teal = k.mat("base", k.TEAL, "plastic")
    band = k.mat("band", k.CREAM, "plastic", colour2=k.ORANGE_L)
    post = k.mat("post", k.ORANGE_D, "plastic", wear=0.3)
    collar = k.mat("collar", k.ORANGE, "plastic")
    ball = k.mat("ball", k.CREAM, "plastic")

    # Base: a chunky domed disc, 1.4 m across, 0.18 m tall, rounded rim.
    k.lathe("base", [
        (0.0, 0.0), (0.62, 0.0), (0.68, 0.03), (0.70, 0.09),
        (0.66, 0.15), (0.55, 0.18), (0.0, 0.18),
    ], at=(0, 0, 0), mat=teal, verts=24)
    # Trim band around the base rim.
    k.tube("band", 0.705, 0.60, 0.07, at=(0, 0, 0.075), mat=band, verts=24)
    # Post from the base up, with a collar where it meets the base.
    k.cyl("post", 0.07, 1.82, at=(0, 0, 0.16 + 1.82 / 2), mat=post, verts=16, bevel=0.015)
    k.cyl("collar", 0.13, 0.10, at=(0, 0, 0.22), mat=collar, verts=16, bevel=0.02)
    # Five rings, biggest at the bottom, stacked on each other.
    rings = [
        (0.53, k.ORANGE), (0.44, k.LIME), (0.35, k.TEAL),
        (0.26, k.PURPLE), (0.17, k.RED),
    ]
    z = 0.18 + 0.085
    for i, (R, colour) in enumerate(rings):
        m = k.mat(f"ring{i}", colour, "plastic", wear=0.2)
        k.torus(f"ring{i}", R, 0.085, at=(0, 0, z), mat=m, major=24, minor=10)
        z += 0.17
    # Ball on top of the post.
    k.sphere("ball", 0.17, at=(0, 0, 1.98), mat=ball, segments=16)
