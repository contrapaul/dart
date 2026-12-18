"""Hydrant: a chunky toy fire hydrant. Purple body on a concrete foot,
orange caps, a dome top, bolts round the flange, a round pumper nozzle on
the front (+Y) and a thin band on the back. 0.5 x 0.5 x 0.8 m."""
import math


def build(k):
    body = k.mat("body", k.PURPLE, "painted")
    dark = k.mat("trim", k.PURPLE_D, "painted")
    caps = k.mat("caps", k.ORANGE, "painted")
    foot = k.mat("foot", k.CONCRETE, "concrete")

    # Concrete foot and a dark flange, bottom at z 0.
    k.cyl("foot", 0.24, 0.07, at=(0, 0, 0.035), mat=foot, verts=12, bevel=0.02, segments=1)
    k.cyl("flange", 0.19, 0.06, at=(0, 0, 0.10), mat=dark, verts=12, bevel=0.015, segments=1)

    # Four orange bolts round the flange.
    for i in range(4):
        a = 2 * math.pi * i / 4
        k.cyl(f"bolt{i}", 0.022, 0.05, at=(0.145 * math.cos(a), 0.145 * math.sin(a), 0.145),
              mat=caps, verts=8, bevel=0.004)

    # The barrel: a slightly bulged lathe from z 0.13 to 0.58.
    k.lathe("barrel", [
        (0.0, 0.0), (0.165, 0.0), (0.172, 0.03), (0.178, 0.10), (0.165, 0.25),
        (0.158, 0.34), (0.165, 0.41), (0.16, 0.45), (0.0, 0.45),
    ], at=(0, 0, 0.13), mat=body, verts=12)

    # Bands: a ring low on the barrel, a thin band high up, and a collar under the dome.
    k.cyl("ring", 0.19, 0.045, at=(0, 0, 0.20), mat=dark, verts=12, bevel=0.01, segments=1)
    k.cyl("back_band", 0.174, 0.035, at=(0, 0, 0.50), mat=dark, verts=12, bevel=0.008, segments=1)
    k.cyl("collar", 0.175, 0.05, at=(0, 0, 0.58), mat=dark, verts=12, bevel=0.012, segments=1)

    # Orange dome top, closing at z 0.80.
    k.lathe("dome", [
        (0.0, 0.0), (0.15, 0.0), (0.152, 0.03), (0.142, 0.085), (0.11, 0.14),
        (0.06, 0.175), (0.0, 0.195),
    ], at=(0, 0, 0.605), mat=caps, verts=12)

    # Two side nozzles on the X axis: dark stub, orange cap, face at x ±0.25.
    for s in (-1, 1):
        k.cyl(f"stub{s}", 0.075, 0.14, at=(s * 0.18, 0, 0.40), rot=(0, 90, 0), mat=dark, verts=12)
        k.cyl(f"cap{s}", 0.105, 0.055, at=(s * 0.2225, 0, 0.40), rot=(0, 90, 0),
              mat=caps, verts=12, bevel=0.012, segments=1)

    # Front (+Y) pumper nozzle: dark stub, orange cap, small hex nut on the cap.
    k.cyl("pumper", 0.09, 0.09, at=(0, 0.165, 0.36), rot=(90, 0, 0), mat=dark, verts=12)
    k.cyl("pumper_cap", 0.11, 0.045, at=(0, 0.2325, 0.36), rot=(90, 0, 0), mat=caps,
          verts=12, bevel=0.01, segments=1)
    k.cyl("pumper_nut", 0.035, 0.03, at=(0, 0.27, 0.36), rot=(90, 0, 0), mat=dark,
          verts=6, bevel=0.004)
