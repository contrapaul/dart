"""Planter: a round concrete planter with a teal rim and an orange trim band,
filled with dark soil and a chunky round green bush (Street family look)."""


def build(k):
    concrete = k.mat("concrete", k.CONCRETE, "concrete")
    teal = k.mat("teal", k.TEAL, "painted")
    orange = k.mat("orange", k.ORANGE, "painted")
    dirt = k.mat("dirt", k.DIRT, "dirt")
    grass = k.mat("grass", k.GRASS, "grass", colour2=k.GRASS_D)

    # Foot and tapered body, bottom at z 0, outer width 1.0 m at the rim.
    k.cyl("foot", 0.42, 0.06, at=(0, 0, 0.03), mat=concrete, verts=16, bevel=0.02)
    k.lathe("body", [(0.0, 0.0), (0.385, 0.0), (0.41, 0.25), (0.46, 0.49), (0.0, 0.49)],
            at=(0, 0, 0.06), mat=concrete, verts=16)

    # Orange trim band around the body, and the teal rim ring on top.
    k.torus("band", 0.425, 0.033, at=(0, 0, 0.30), mat=orange, major=12, minor=6)
    k.tube("rim", 0.50, 0.365, 0.10, at=(0, 0, 0.60), mat=teal, verts=16)

    # Soil disc inside the rim, a little above it.
    k.cyl("soil", 0.37, 0.08, at=(0, 0, 0.63), mat=dirt, verts=16)

    # The bush: one big round ball (top at z 1.0) with two smaller ones in it.
    k.sphere("bush_main", 0.31, at=(0, 0, 0.69), mat=grass, segments=12)
    k.sphere("bush_a", 0.165, at=(0.19, 0.07, 0.72), mat=grass, segments=8)
    k.sphere("bush_b", 0.155, at=(-0.18, -0.10, 0.73), mat=grass, segments=8)

    # Two pebbles on the soil for detail.
    p = k.sphere("pebble_a", 0.055, at=(0.22, 0.19, 0.665), mat=concrete, segments=6)
    k.dup(p, "pebble_b", at=(-0.15, 0.24, 0.66))
