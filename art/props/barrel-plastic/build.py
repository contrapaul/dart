"""Plastic drum: teal lathed body with two rounded ribs, a cream band, a
knurled screw cap on top, a fill bung on the front shoulder and a vent on the back."""

import math


def build(k):
    teal = k.mat("teal", k.TEAL, "plastic", wear=0.15)
    teal_d = k.mat("teal_d", k.TEAL_D, "plastic", wear=0.3)
    cream = k.mat("cream", k.CREAM, "plastic", wear=0.2)
    steel = k.mat("steel", k.STEEL, "metal", wear=0.4)

    # Body: lathed drum, bulge to r 0.26, shoulder tapers to the neck at z 0.82, closed.
    profile = [
        (0.0, 0.0), (0.24, 0.0), (0.26, 0.05), (0.26, 0.70),
        (0.24, 0.76), (0.16, 0.80), (0.13, 0.82), (0.0, 0.82),
    ]
    k.lathe("body", profile, at=(0, 0, 0), mat=teal, verts=16)

    # Two rounded ribs around the body.
    k.torus("rib_lo", 0.26, 0.03, at=(0, 0, 0.25), mat=teal_d, major=16, minor=8)
    k.torus("rib_hi", 0.26, 0.03, at=(0, 0, 0.55), mat=teal_d, major=16, minor=8)

    # Cream band between the ribs.
    k.cyl("band", 0.265, 0.10, at=(0, 0, 0.40), mat=cream, verts=16)

    # Base ring, z 0 to 0.05.
    k.tube("base_ring", 0.28, 0.23, 0.05, at=(0, 0, 0.025), mat=teal_d, verts=16)

    # Screw cap on top: z 0.82 to 0.90, with six knurl ridges.
    k.cyl("cap", 0.14, 0.08, at=(0, 0, 0.86), mat=teal_d, verts=16, bevel=0.01)
    for i in range(6):
        a = math.radians(i * 60)
        k.box(f"ridge{i}", (0.05, 0.04, 0.06),
              at=(0.15 * math.cos(a), 0.15 * math.sin(a), 0.86),
              rot=(0, 0, i * 60), mat=teal_d)

    # Fill bung on the front shoulder (+Y), vent on the back.
    k.cyl("bung", 0.045, 0.045, at=(0, 0.13, 0.795), mat=steel, verts=12)
    k.cyl("vent", 0.03, 0.04, at=(0, -0.13, 0.79), mat=cream, verts=12)
