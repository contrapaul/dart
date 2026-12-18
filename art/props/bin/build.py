"""Litter bin: a round purple bin on a concrete foot, with a cut opening under
a hood on the front (+Y), an orange band, a domed lid and a knob on top."""


def build(k):
    body = k.mat("body", k.PURPLE, "plastic")
    trim = k.mat("trim", k.PURPLE_D, "plastic", wear=0.4)
    base = k.mat("base", k.CONCRETE, "concrete")
    accent = k.mat("accent", k.ORANGE, "plastic")
    steel = k.mat("steel", k.STEEL_D, "metal")
    dark = k.mat("dark", k.INK, "plastic")

    # Concrete foot and a steel pedal at the front bottom.
    k.cyl("foot", 0.27, 0.10, at=(0, 0, 0.05), mat=base, verts=16, bevel=0.02)
    k.box("pedal", (0.16, 0.09, 0.05), at=(0, 0.235, 0.025), mat=steel, bevel=0.01)

    # The round body, z 0.08 to 0.80, gently bulged.
    body_profile = [
        (0.0, 0.0), (0.235, 0.0), (0.245, 0.05), (0.26, 0.28), (0.265, 0.48),
        (0.26, 0.64), (0.25, 0.70), (0.245, 0.72), (0.0, 0.72),
    ]
    body_ob = k.lathe("body", body_profile, at=(0, 0, 0.08), mat=body, verts=16)

    # A dark trim ring low on the body.
    k.torus("ring_low", 0.262, 0.02, at=(0, 0, 0.26), mat=trim, major=16, minor=6)

    # The opening: cut a hole through the front wall, z 0.40 to 0.64, then a
    # dark throat panel just inside it so the hole does not read as hollow.
    cutter = k.box("cutter", (0.30, 0.44, 0.24), at=(0, 0.14, 0.52), mat=dark)
    k.cut(body_ob, cutter)
    k.box("throat", (0.27, 0.02, 0.21), at=(0, -0.068, 0.52), mat=dark)

    # A hood over the opening.
    k.box("hood", (0.34, 0.12, 0.045), at=(0, 0.235, 0.675), rot=(-12, 0, 0),
          mat=trim, bevel=0.012)

    # Collar and orange band under the lid.
    k.cyl("collar", 0.285, 0.07, at=(0, 0, 0.815), mat=trim, verts=16, bevel=0.015)
    k.cyl("band", 0.272, 0.035, at=(0, 0, 0.745), mat=accent, verts=16)

    # Domed lid and knob, top at z 1.0.
    lid_profile = [
        (0.0, 0.0), (0.29, 0.0), (0.28, 0.02), (0.245, 0.06),
        (0.16, 0.095), (0.06, 0.115), (0.0, 0.12),
    ]
    k.lathe("lid", lid_profile, at=(0, 0, 0.85), mat=trim, verts=16)
    k.sphere("knob", 0.045, at=(0, 0, 0.972), mat=accent, scale=(1, 1, 0.6), segments=10)
