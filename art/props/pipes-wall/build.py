"""Wall pipes: three parallel pipes along X on a concrete wall, held by orange
brackets, the top pipe bending up at the right end. Front faces +Y."""


def build(k):
    wall = k.mat("wall", k.CONCRETE, "concrete")
    steel = k.mat("steel", k.STEEL_D, "painted", axis="X")
    fit = k.mat("fit", k.ORANGE, "painted")
    trim = k.mat("trim", k.TEAL, "painted")

    # Backing wall, dark skirting, teal band up top, pilasters on the back.
    k.box("wall", (4.0, 0.14, 2.5), at=(0, -0.18, 1.25), mat=wall, bevel=0.02)
    k.box("skirting", (4.0, 0.05, 0.28), at=(0, -0.085, 0.14), mat=steel, bevel=0.01)
    k.box("band", (4.0, 0.04, 0.12), at=(0, -0.09, 2.34), mat=trim, bevel=0.01)
    for s in (-1, 1):
        k.box(f"pilaster{s}", (0.16, 0.05, 2.5), at=(s * 1.6, -0.275, 1.25), mat=steel, bevel=0.01)

    # The three pipes: low and middle run the full width, the high one
    # bends up at the right end.
    PY = 0.05                      # pipe centre line, in front of the wall
    X0, X1 = -1.94, 1.94
    rows = [("lo", 0.62, 0.10), ("mid", 1.30, 0.13), ("hi", 1.98, 0.10)]
    k.pipe("pipe_lo", [(X0, PY, 0.62), (X1, PY, 0.62)], 0.10, mat=steel)
    k.pipe("pipe_mid", [(X0, PY, 1.30), (X1, PY, 1.30)], 0.13, mat=steel)
    k.pipe("pipe_hi", [(X0, PY, 1.98), (1.50, PY, 1.98), (1.50, PY, 2.30)], 0.10, mat=steel)

    # Brackets to the wall (plate + arm + collar) under each pipe.
    for name, z, r in rows:
        for i, bx in enumerate((-1.35, 1.05)):
            k.box(f"plate_{name}{i}", (0.20, 0.03, 0.30), at=(bx, -0.095, z), mat=fit, bevel=0.01)
            k.box(f"arm_{name}{i}", (0.08, 0.20, 0.08), at=(bx, 0.0, z), mat=fit, bevel=0.01)
            k.cyl(f"collar_{name}{i}", r + 0.035, 0.10, at=(bx, PY, z), rot=(0, 90, 0),
                  mat=fit, verts=12, bevel=0.01)

    # Flanges on the open ends, and a cap on the upturned pipe.
    for name, z, r in (("lo", 0.62, 0.10), ("mid", 1.30, 0.13)):
        for s, fx in ((-1, X0 - 0.025), (1, X1 + 0.025)):
            k.cyl(f"flange_{name}{s}", r + 0.05, 0.07, at=(fx, PY, z), rot=(0, 90, 0),
                  mat=fit, verts=12, bevel=0.01)
    k.cyl("flange_hi", 0.15, 0.07, at=(X0 - 0.025, PY, 1.98), rot=(0, 90, 0), mat=fit, verts=12, bevel=0.01)
    k.cyl("cap_hi", 0.14, 0.06, at=(1.50, PY, 2.33), mat=fit, verts=12, bevel=0.01)