"""Toy moulding machine: a long machine with a hopper on top, panels and lamps
on the body, and a chute dropping finished toy balls into a bin."""


def build(k):
    # Materials.
    body = k.mat("body", k.TEAL, "painted", wear=0.3)
    trim = k.mat("trim", k.ORANGE, "plastic", wear=0.4)
    steel = k.mat("steel", k.STEEL, "metal")
    dark = k.mat("dark", k.CHARCOAL, "plastic")
    skid = k.mat("skid", k.CONCRETE, "concrete")
    hazard = k.mat("hazard", k.ORANGE, "stripes", colour2=k.CHARCOAL)
    lamp = k.mat("lamp", k.ORANGE_L, "glow")
    ball = k.mat("ball", k.PURPLE, "plastic")

    # Base skid and hazard band on its front edge.
    k.box("skid", (3.5, 1.8, 0.16), at=(0, 0, 0.08), mat=skid, bevel=0.02)
    k.box("skid_band", (3.5, 0.05, 0.1), at=(0, 0.875, 0.08), mat=hazard, bevel=0.01)

    # Main body and its orange cap band.
    k.box("body", (2.3, 1.6, 1.3), at=(-0.6, 0, 0.81), mat=body, bevel=0.03)
    k.box("cap", (2.3, 1.66, 0.1), at=(-0.6, 0, 1.51), mat=trim, bevel=0.02)

    # Hopper: closed lathe frustum with a steel rim, on a collar over the cap.
    k.box("collar", (0.62, 0.62, 0.14), at=(-1.15, 0, 1.6), mat=steel, bevel=0.02)
    k.lathe("hopper", [(0, 1.55), (0.26, 1.62), (0.26, 1.8), (0.54, 2.33), (0, 2.39)],
            at=(-1.15, 0, 0), mat=trim, verts=24)
    k.torus("hopper_rim", 0.52, 0.045, at=(-1.15, 0, 2.355), mat=steel)
    # Small exhaust stack on the cap, right of the hopper.
    k.cyl("stack", 0.09, 0.34, at=(0.35, 0.35, 1.72), mat=steel, verts=16)
    k.torus("stack_rim", 0.09, 0.025, at=(0.35, 0.35, 1.87), mat=dark)

    # Front panels, recessed look via thin proud plates.
    k.box("panel_a", (1.4, 0.05, 0.78), at=(-0.78, 0.81, 0.82), mat=dark, bevel=0.01)
    k.box("panel_b", (0.5, 0.05, 0.78), at=(0.28, 0.81, 0.82), mat=dark, bevel=0.01)
    # Rivets on the big panel corners.
    for x in (-1.42, -0.14):
        for z in (0.5, 1.14):
            k.sphere(f"rivet{x}{z}", 0.032, at=(x, 0.845, z), mat=steel, segments=8)

    # Three glow lamps with steel sockets along the top of the front.
    for x in (-1.3, -0.85, -0.4):
        k.cyl(f"socket{x}", 0.05, 0.06, at=(x, 0.81, 1.3), rot=(90, 0, 0), mat=steel, verts=12)
        k.sphere(f"lamp{x}", 0.05, at=(x, 0.85, 1.3), mat=lamp, segments=8)

    # Control box with two knobs on the front right.
    k.box("control", (0.44, 0.1, 0.5), at=(0.3, 0.83, 0.95), mat=steel, bevel=0.015)
    for z in (0.85, 1.05):
        k.cyl(f"knob{z}", 0.035, 0.03, at=(0.3, 0.885, z), rot=(90, 0, 0), mat=trim, verts=12)

    # Vent strips on the back.
    for x in (-1.45, -1.25, -1.05):
        k.box(f"vent{x}", (0.09, 0.05, 0.55), at=(x, -0.815, 0.9), mat=hazard, bevel=0.008)
    # Back panel and a pipe running up the back to the hopper end.
    k.box("panel_back", (1.6, 0.05, 0.9), at=(-0.55, -0.825, 0.85), mat=dark, bevel=0.01)
    # Pipe down the back face, left of the panel, with a cap on top.
    k.pipe("pipe_back", [(-1.55, -0.83, 0.2), (-1.55, -0.83, 1.35)], 0.06, steel)
    k.sphere("pipe_cap", 0.07, at=(-1.55, -0.83, 1.38), mat=steel, segments=8)

    # Chute: sloped bed and two rails, from the body's right end down to the bin.
    k.box("chute", (0.95, 0.4, 0.07), at=(0.92, 0.3, 0.93), rot=(0, 28, 20), mat=steel, bevel=0.01)
    k.box("chute_rail_a", (0.95, 0.05, 0.18), at=(0.906, 0.476, 1.018), rot=(0, 28, 20), mat=trim, bevel=0.01)
    k.box("chute_rail_b", (0.95, 0.05, 0.18), at=(1.022, 0.156, 1.018), rot=(0, 28, 20), mat=trim, bevel=0.01)
    # One ball at the chute mouth, three piled in the bin.
    k.sphere("ball_mouth", 0.09, at=(1.34, 0.44, 0.63), mat=ball, segments=12)
    k.box("bin_floor", (0.72, 0.62, 0.06), at=(1.3, 0.4, 0.03), mat=trim, bevel=0.01)
    k.box("bin_front", (0.72, 0.06, 0.5), at=(1.3, 0.68, 0.31), mat=trim, bevel=0.01)
    k.box("bin_back", (0.72, 0.06, 0.5), at=(1.3, 0.12, 0.31), mat=trim, bevel=0.01)
    k.box("bin_left", (0.06, 0.5, 0.5), at=(0.97, 0.4, 0.31), mat=trim, bevel=0.01)
    k.box("bin_right", (0.06, 0.5, 0.5), at=(1.63, 0.4, 0.31), mat=trim, bevel=0.01)
    k.sphere("ball_a", 0.11, at=(1.14, 0.32, 0.17), mat=ball, segments=12)
    k.sphere("ball_b", 0.11, at=(1.44, 0.47, 0.17), mat=ball, segments=12)
    k.sphere("ball_c", 0.11, at=(1.28, 0.4, 0.36), mat=ball, segments=12)