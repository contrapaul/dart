"""Fence panel: two posts with feet and caps, top and bottom rails, and a
grid of thin bars between (the brief for the Ground and cover group)."""


def build(k):
    plate = k.mat("plate", k.CONCRETE, "concrete")
    frame = k.mat("frame", k.TEAL, "painted", wear=0.25)
    cap = k.mat("cap", k.ORANGE, "plastic", wear=0.2)
    mesh = k.mat("mesh", k.STEEL, "metal", axis="Z")

    # Posts at x = +/-1.40 (outer edge +/-1.48, caps reach +/-1.50 => 3.0 m wide).
    for s in (-1, 1):
        k.box(f"plate{s}", (0.20, 0.19, 0.05), at=(s * 1.40, 0, 0.025), mat=plate, bevel=0.012)
        k.box(f"post{s}", (0.16, 0.16, 1.85), at=(s * 1.40, 0, 0.975), mat=frame, bevel=0.02)
        k.box(f"cap{s}", (0.20, 0.20, 0.10), at=(s * 1.40, 0, 1.95), mat=cap, bevel=0.025)
    # Top and bottom rails, running into the posts.
    for nm, z in (("bot", 0.16), ("top", 1.78)):
        k.box(f"rail{nm}", (2.80, 0.10, 0.12), at=(0, 0, z), mat=frame, bevel=0.015)
    # Vertical mesh bars between the rails (0.06 m, the chunky minimum).
    span, n = 2.64, 14
    for i in range(n):
        x = -span / 2 + (i + 1) * span / (n + 1)
        k.box(f"bar{i}", (0.06, 0.05, 1.56), at=(x, 0, 0.97), mat=mesh, bevel=0.01, segments=1)
    # Two horizontal bars make the grid; they overlap the posts.
    for z in (0.72, 1.27):
        k.box(f"grid{z:.2f}", (2.68, 0.05, 0.05), at=(0, 0, z), mat=mesh, bevel=0.01, segments=1)
    # Bolt heads on the front (+Y) at the rail-post joints.
    for s in (-1, 1):
        for z in (0.16, 1.78):
            k.cyl(f"bolt{s}{z:.2f}", 0.03, 0.03, at=(s * 1.40, 0.085, z), rot=(90, 0, 0), mat=cap, verts=10)
