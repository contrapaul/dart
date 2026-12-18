"""Stairs tall: a straight flight of 10 concrete steps rising 3 m toward the
back (-Y), with steel stringers, posts and a handrail on both sides.
Wall-4m family: concrete body, dark skirting with a teal cap strip, orange
trim (here: step nosings and the back trim band), steel bolt heads."""

import math


def build(k):
    wall = k.mat("wall", k.CONCRETE, "concrete", colour2=k.CONCRETE_D)
    skirt = k.mat("skirt", k.STEEL_D, "painted", wear=0.4)
    cap = k.mat("cap", k.TEAL, "painted")
    trim = k.mat("trim", k.ORANGE, "painted")
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.STEEL_L, "metal")

    RISE, TREAD = 0.3, 0.5          # per step
    N = 10                          # steps
    RAIL_A = -math.degrees(math.atan2(RISE * N / 2, N * TREAD / 2))  # slope angle

    # Steps: each box runs from the back (y -2.5) up to the front of that
    # step, so the union reads as a staircase. Front of step 1 is at y +2.5.
    for i in range(1, N + 1):
        f = N * TREAD / 2 - TREAD * (i - 1)          # front face of step i
        k.box(f"step{i:02d}", (1.6, f + N * TREAD / 2, RISE * i),
              at=(0, (f - N * TREAD / 2) / 2, RISE * i / 2), mat=wall, bevel=0.02)
        # Orange nosing on the front edge of every tread.
        k.box(f"nosing{i:02d}", (1.6, 0.16, 0.08), at=(0, f - 0.04, RISE * i - 0.02),
              mat=trim, bevel=0.015)

    for s in (-1, 1):
        # Stringer: solid steel side wall whose slope follows the nosing line
        # (k.wedge rises toward +Y, so flip it: full height at the back).
        k.wedge(f"stringer{s}", (0.2, N * TREAD, RISE * N), at=(s * 0.86, 0, RISE * N / 2),
                rot=(0, 0, 180), mat=steel, bevel=0.02)
        # Handrail: ends at y +/-2.4, 0.5 m above the nosing line (keeps the
        # whole model inside the 3.6 m height tolerance).
        k.box(f"rail{s}", (0.12, 5.6, 0.12), at=(s * 0.86, 0, 2.0),
              rot=(RAIL_A, 0, 0), mat=steel, bevel=0.02)
        # Posts from the stringer slope up into the rail.
        for y in (2.2, 0.7, -0.8, -2.2):
            zt = RISE * N / (N * TREAD) * (N * TREAD / 2 - y)   # stringer top at y
            k.box(f"post{s}{y}", (0.1, 0.1, 0.6), at=(s * 0.86, y, zt + 0.25),
                  mat=steel, bevel=0.015)
        # Bolt heads on the outer face of each stringer.
        for y in (1.2, -0.3, -1.8):
            zb = RISE * N / (N * TREAD) * (N * TREAD / 2 - y) - 0.3
            k.cyl(f"bolt{s}{y}", 0.035, 0.05, at=(s * 0.975, y, zb),
                  rot=(0, 90, 0), mat=bolt, verts=12)

    # Back (-Y): dark skirting with a teal cap strip and an orange trim band
    # at the top, the same recipe as wall-4m, on the face of the top step.
    k.box("skirt-back", (1.6, 0.1, 0.5), at=(0, -2.52, 0.25), mat=skirt, bevel=0.015)
    k.box("cap-back", (1.6, 0.1, 0.08), at=(0, -2.52, 0.54), mat=cap, bevel=0.01)
    k.box("trim-back", (1.6, 0.1, 0.3), at=(0, -2.52, 2.85), mat=trim, bevel=0.015)
    # Front (+Y): dark skirting band under the first step.
    k.box("skirt-front", (1.6, 0.1, 0.24), at=(0, 2.52, 0.12), mat=skirt, bevel=0.015)
