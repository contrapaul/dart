"""Stairs short: a straight flight of 4 concrete steps (0.3 m rise, 0.6 m
tread) rising 1.2 m toward the back (-Y), with a low concrete side wall on
each side, teal caps, orange nosings, and the wall-4m skirting/cap/trim
recipe on the back face."""


def build(k):
    wall = k.mat("wall", k.CONCRETE, "concrete", colour2=k.CONCRETE_D)
    skirt = k.mat("skirt", k.STEEL_D, "painted", wear=0.4)
    cap = k.mat("cap", k.TEAL, "painted")
    trim = k.mat("trim", k.ORANGE, "painted")
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.STEEL_L, "metal")

    RISE, TREAD, N = 0.3, 0.6, 4
    D = TREAD * N            # 2.4 depth
    W = 2.0                  # total width
    WT = 0.16                # side wall thickness
    STEP_W = W - 2 * WT      # 1.68 between the walls
    LOW = 0.15               # parapet height above each tread

    # Steps: each box runs from the back (y -D/2) up to the front of that
    # step, so the union reads as a staircase. Front of step 1 is at y +D/2.
    for i in range(1, N + 1):
        f = D / 2 - TREAD * (i - 1)                    # front face of step i
        h = RISE * i
        k.box(f"step{i}", (STEP_W, f + D / 2, h),
              at=(0, (f - D / 2) / 2, h / 2), mat=wall, bevel=0.02)
        # Orange nosing on the front edge of every tread.
        k.box(f"nosing{i}", (STEP_W, 0.16, 0.08), at=(0, f - 0.04, h - 0.02),
              mat=trim, bevel=0.015)

    # Low side walls, stepping up with the flight, flush with the top step.
    # Teal cap strip along each wall segment, wall-4m style.
    for s in (-1, 1):
        for i in range(1, N + 1):
            f = D / 2 - TREAD * (i - 1)
            h = min(RISE * i + LOW, RISE * N)          # top step stays at 1.2
            x = s * (W / 2 - WT / 2)
            k.box(f"wall{s}{i}", (WT, f + D / 2, h),
                  at=(x, (f - D / 2) / 2, h / 2), mat=wall, bevel=0.02)
            k.box(f"wcap{s}{i}", (WT + 0.02, f + D / 2, 0.06),
                  at=(x, (f - D / 2) / 2, h + 0.03), mat=cap, bevel=0.01)
        # Bolt heads on the outer face of the walls.
        for y, z in ((0.3, 0.5), (-0.9, 0.8)):
            k.cyl(f"bolt{s}{y}", 0.035, 0.05, at=(s * (W / 2 + 0.02), y, z),
                  rot=(0, 90, 0), mat=bolt, verts=12)

    # Back (-Y): dark skirting, teal cap strip and an orange trim band on
    # the face of the top step, the same recipe as wall-4m.
    k.box("skirt-back", (STEP_W, 0.1, 0.5), at=(0, -D / 2 - 0.05, 0.25),
          mat=skirt, bevel=0.015)
    k.box("cap-back", (STEP_W, 0.1, 0.08), at=(0, -D / 2 - 0.05, 0.54),
          mat=cap, bevel=0.01)
    k.box("trim-back", (STEP_W, 0.1, 0.3), at=(0, -D / 2 - 0.05, 1.05),
          mat=trim, bevel=0.015)
    # Front (+Y): dark skirting band under the first step.
    k.box("skirt-front", (STEP_W, 0.1, 0.24), at=(0, D / 2 + 0.05, 0.12),
          mat=skirt, bevel=0.015)
