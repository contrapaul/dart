"""Railway level crossing: a teal post on a concrete plinth, a crossed striped
crossbuck with two red lamps under it, a bell box on the back, and a striped
barrier arm lowered across the road."""


def build(k):
    base = k.mat("base", k.CONCRETE, "concrete")
    pole = k.mat("pole", k.TEAL, "painted")
    trim = k.mat("trim", k.TEAL_D, "painted")
    stripe = k.mat("stripe", k.ORANGE, "stripes", colour2=k.INK)
    accent = k.mat("accent", k.ORANGE, "painted")
    lens = k.mat("lens", k.RED, "glow", glow=2)
    steel = k.mat("steel", k.STEEL, "metal")

    # Plinth and foot, bottom at z 0.
    k.box("plinth", (0.55, 1.0, 0.22), at=(0, 0, 0.11), mat=base, bevel=0.03)
    k.cyl("foot", 0.20, 0.18, at=(0, 0, 0.31), mat=base, verts=16, bevel=0.02)

    # Post from z 0.4 to 3.4 with an orange cap.
    k.cyl("post", 0.085, 3.0, at=(0, 0, 1.9), mat=pole, verts=16)
    k.cyl("cap", 0.11, 0.08, at=(0, 0, 3.44), mat=accent, verts=16, bevel=0.015)

    # Crossbuck: two crossed striped boards on the front of the post.
    for s, nm in ((1, "cross_a"), (-1, "cross_b")):
        k.box(nm, (1.3, 0.07, 0.3), at=(0, 0.12, 2.8), rot=(0, 45 * s, 0),
              mat=stripe, bevel=0.01)

    # Two round red lamps under the crossbuck, on a bracket on the post front.
    k.box("bracket", (0.52, 0.06, 0.12), at=(0, 0.10, 2.0), mat=trim, bevel=0.01)
    for s in (-1, 1):
        k.cyl(f"housing{s}", 0.15, 0.12, at=(s * 0.2, 0.15, 2.0), rot=(90, 0, 0),
              mat=trim, verts=16, bevel=0.01)
        k.cyl(f"lens{s}", 0.115, 0.04, at=(s * 0.2, 0.22, 2.0), rot=(90, 0, 0),
              mat=lens, verts=16)
        k.torus(f"rim{s}", 0.13, 0.025, at=(s * 0.2, 0.21, 2.0), rot=(90, 0, 0),
                mat=accent, major=16, minor=6)
        k.box(f"visor{s}", (0.26, 0.10, 0.04), at=(s * 0.2, 0.20, 2.16),
              mat=accent, bevel=0.01)

    # Bell box on the back with a steel bell hanging under it.
    k.box("bellbox", (0.26, 0.22, 0.26), at=(0, -0.18, 1.7), mat=trim, bevel=0.02)
    k.lathe("bell", [(0.0, 0.20), (0.05, 0.19), (0.055, 0.13), (0.12, 0.03),
                     (0.13, 0.0), (0.0, 0.0)], at=(0, -0.18, 1.42), mat=steel,
            verts=16)
    k.sphere("clapper", 0.035, at=(0, -0.18, 1.40), mat=steel, segments=8)

    # Barrier: motor box on the post, striped arm lowered across 3.5 m in X.
    k.box("motor", (0.3, 0.3, 0.34), at=(0, 0, 1.03), mat=pole, bevel=0.025)
    for s in (-1, 1):
        for z in (0.94, 1.12):
            k.cyl(f"bolt{s}{z:.2f}", 0.025, 0.04, at=(s * 0.09, 0.16, z),
                  rot=(90, 0, 0), mat=accent, verts=12)
    # Two collar rings on the post.
    k.cyl("collar_low", 0.10, 0.06, at=(0, 0, 0.72), mat=trim, verts=16, bevel=0.01)
    k.cyl("collar_high", 0.10, 0.06, at=(0, 0, 1.38), mat=trim, verts=16, bevel=0.01)
    # The arm pivots on the motor's front face and reaches 3.5 m to +X; a
    # counterweight sits on the short end.
    k.cyl("pivot", 0.08, 0.12, at=(0, 0.21, 1.1), rot=(90, 0, 0), mat=accent, verts=16)
    arm_stripe = k.mat("arm_stripe", k.ORANGE, "stripes", colour2=k.INK, axis="Y", scale=1.5)
    k.box("arm", (3.5, 0.14, 0.22), at=(1.85, 0.32, 1.1), mat=arm_stripe, bevel=0.02)
    k.box("endcap", (0.12, 0.2, 0.3), at=(3.6, 0.32, 1.1), mat=accent, bevel=0.02)
    k.box("counterweight", (0.4, 0.2, 0.34), at=(-0.35, 0.32, 1.1), mat=pole, bevel=0.03)