"""Ladder: a steel wall ladder 4.0 m tall, 0.6 m wide, 0.2 m deep.
Two steel rails, rungs every 0.3 m, two orange wall brackets at the back (-Y),
bolt heads, orange caps on the rail tops."""


def build(k):
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    orange = k.mat("accent", k.ORANGE, "painted", wear=0.3)
    bolt = k.mat("bolt", k.STEEL_L, "metal")

    RAIL_X = 0.255      # rail centres
    RAIL_W = 0.09       # rail width (x)
    RAIL_D = 0.10       # rail depth (y), rails occupy y -0.01 to 0.09
    RAIL_Y = 0.04
    H = 4.0

    # Rails stop just below the caps so the caps finish the top at 4.0 m.
    for sx in (-1, 1):
        k.box(f"rail{sx:+d}", (RAIL_W, RAIL_D, 3.94), at=(sx * RAIL_X, RAIL_Y, 1.97),
              mat=steel, bevel=0.02)
        # Orange cap on each rail top.
        k.box(f"cap{sx:+d}", (RAIL_W + 0.01, RAIL_D + 0.02, 0.08), at=(sx * RAIL_X, RAIL_Y, 3.96),
              mat=orange, bevel=0.015)

    # Rungs every 0.3 m from 0.3 to 3.9 m, cylinders lying along X.
    z = 0.3
    while z <= 3.91:
        k.cyl(f"rung{z:.1f}", 0.038, 0.51, at=(0, RAIL_Y, z), rot=(0, 90, 0),
              mat=steel, verts=12)
        z += 0.3

    # Two wall brackets at the back (-Y): arm from the rail to a wall plate.
    for bz in (1.05, 3.15):
        for sx in (-1, 1):
            k.box(f"arm{sx:+d}_{bz:.1f}", (RAIL_W, 0.09, 0.08),
                  at=(sx * RAIL_X, -0.045, bz), mat=orange, bevel=0.015)
            k.box(f"plate{sx:+d}_{bz:.1f}", (0.12, 0.03, 0.14),
                  at=(sx * RAIL_X, -0.085, bz), mat=orange, bevel=0.015)
            # Bolt heads on the front (+Y) face of each rail at the bracket.
            k.cyl(f"bolt{sx:+d}_{bz:.1f}", 0.025, 0.03, at=(sx * RAIL_X, 0.085, bz),
                  rot=(90, 0, 0), mat=bolt, verts=12)
