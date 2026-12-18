"""Watchtower: four wood legs with cross braces, a ladder up the front (+Y),
and a cabin with an open window band under a pyramid roof.

Parts (centre, size in metres):
  4 legs   0.24x0.24x5.4   at (+-1.15, +-1.15, 2.7)      wood
  4 feet   0.42x0.42x0.22  at leg bases, z 0.11          concrete
  4 bands  2.54x0.14x0.16  at z 2.7, between legs        wood
  16 braces 0.1 sq, X per face per bay (0.3-2.7, 2.7-5.3) wood
  floor    2.9x2.9x0.2     z 5.4-5.6                     concrete
  4 posts  0.18x0.18x1.4   at (+-1.36, +-1.36), z 5.6-7.0 teal
  4 walls  0.65 tall       z 5.6-6.25, cabin perimeter   teal
  4 lintels 0.2 tall       z 6.85-7.05                   orange
  roof     gable, base 3.3 x 3.2, z 7.05-8.0              orange
  ladder   2 rails + 9 rungs on the front (+Y)           orange
"""
import math


def build(k):
    wood = k.mat("wood", k.WOOD, "wood", colour2=k.WOOD_D)
    teal = k.mat("teal", k.TEAL, "painted")
    orange = k.mat("orange", k.ORANGE, "plastic")
    concrete = k.mat("concrete", k.CONCRETE, "concrete", colour2=k.CONCRETE_D)

    # --- legs and feet -------------------------------------------------
    L = 1.15            # leg centre offset in x and y
    leg_top = 5.4
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"leg{sx}{sy}", (0.24, 0.24, leg_top),
                  at=(sx * L, sy * L, leg_top / 2), mat=wood, bevel=0.03)
            k.box(f"foot{sx}{sy}", (0.42, 0.42, 0.22),
                  at=(sx * L, sy * L, 0.11), mat=concrete, bevel=0.03, segments=1)

    # --- mid band between the legs -------------------------------------
    for s in (-1, 1):
        k.box(f"bandx{s}", (2.54, 0.14, 0.16), at=(0, s * L, 2.7),
              mat=wood, bevel=0.02, segments=1)
        k.box(f"bandy{s}", (0.14, 2.54, 0.16), at=(s * L, 0, 2.7),
              mat=wood, bevel=0.02, segments=1)

    # --- cross braces: an X on each face in each bay --------------------
    for z0, z1 in ((0.3, 2.7), (2.7, 5.3)):
        dz = z1 - z0
        span = 2 * L
        length = math.hypot(span, dz)
        ang = math.degrees(math.atan2(dz, span))
        zc = (z0 + z1) / 2
        for s in (-1, 1):
            for a in (-ang, ang):
                # front and back faces: braces lie in the XZ plane
                k.box(f"brX{s}{a:+.0f}", (length, 0.1, 0.1), at=(0, s * L, zc),
                      rot=(0, a, 0), mat=wood, bevel=0.015, segments=1)
                # side faces: braces lie in the YZ plane
                k.box(f"brY{s}{a:+.0f}", (0.1, length, 0.1), at=(s * L, 0, zc),
                      rot=(a, 0, 0), mat=wood, bevel=0.015, segments=1)

    # --- cabin: floor, posts, lower walls, lintel band ------------------
    k.box("floor", (2.9, 2.9, 0.2), at=(0, 0, 5.5), mat=concrete, bevel=0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"post{sx}{sy}", (0.18, 0.18, 1.4),
                  at=(sx * 1.36, sy * 1.36, 6.3), mat=teal, bevel=0.02, segments=1)
    for s in (-1, 1):
        k.box(f"wallx{s}", (2.54, 0.12, 0.65), at=(0, s * 1.39, 5.925),
              mat=teal, bevel=0.02, segments=1)
        k.box(f"wally{s}", (0.12, 2.54, 0.65), at=(s * 1.39, 0, 5.925),
              mat=teal, bevel=0.02, segments=1)
        k.box(f"lintelx{s}", (2.9, 0.14, 0.2), at=(0, s * 1.38, 6.95),
              mat=orange, bevel=0.02, segments=1)
        k.box(f"lintely{s}", (0.14, 2.9, 0.2), at=(s * 1.38, 0, 6.95),
              mat=orange, bevel=0.02, segments=1)

    # --- gable roof: ridge along X, gables facing front and back --------
    k.prism("roof", [(-1.65, 0), (0, 0.95), (1.65, 0)], 3.2, at=(0, 0, 7.05),
            mat=orange, bevel=0.02)

    # --- ladder up the front (+Y) ---------------------------------------
    for s in (-1, 1):
        k.box(f"rail{s}", (0.09, 0.1, 5.75), at=(s * 0.4, 1.5, 2.875),
              mat=orange, bevel=0.015, segments=1)
    for i in range(9):
        k.box(f"rung{i}", (0.86, 0.08, 0.08), at=(0, 1.5, 0.7 + i * 0.6),
              mat=orange, bevel=0.012, segments=1)
