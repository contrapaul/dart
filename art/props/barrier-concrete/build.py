"""Concrete road barrier: wide base tapering to a narrow top, with an orange
and cream hazard stripe band along the sides, lifting holes near the crest,
an orange cap and reflector plates low on the faces."""
import math


def build(k):
    concrete = k.mat("concrete", k.CONCRETE, "concrete")
    hazard = k.mat("hazard", k.ORANGE, "stripes", colour2=k.CREAM, axis="Y")
    orange = k.mat("orange", k.ORANGE, "plastic")
    cream = k.mat("cream", k.CREAM, "plastic")

    # Body: side profile (Y-Z) trapezoid, base 0.6 deep, top 0.3 deep,
    # extruded 2.0 m along X. Built as a front-view outline rotated 90 deg.
    outline = [(-0.30, 0.0), (0.30, 0.0), (0.15, 0.9), (-0.15, 0.9)]
    body = k.prism("body", outline, 2.0, at=(0, 0, 0), rot=(0, 0, 90), mat=concrete, bevel=0.02)

    # Lifting holes through the narrow crest near the top ends, axis along Y.
    for s in (-1, 1):
        k.cut(body, k.cyl(f"holecut{s}", 0.05, 0.5, at=(s * 0.82, 0, 0.78), rot=(90, 0, 0), mat=concrete, verts=12))

    # Hazard stripe band wrapping the body at mid height.
    k.box("band", (1.9, 0.5, 0.16), at=(0, 0, 0.50), mat=hazard, bevel=0.02)
    # Thin orange trim lines just above and below the band.
    for z in (0.415, 0.585):
        k.box(f"trim{z:.3f}", (1.9, 0.5, 0.03), at=(0, 0, z), mat=orange, bevel=0.008)

    # Orange cap on the crest, top face exactly at 0.9 m.
    k.box("cap", (1.9, 0.34, 0.05), at=(0, 0, 0.875), mat=orange, bevel=0.015)

    # Bolts at the band ends, front and back.
    for s in (-1, 1):
        for t in (-1, 1):
            k.cyl(f"bolt{s}{t}", 0.028, 0.05, at=(s * 0.85, t * 0.26, 0.50), rot=(90, 0, 0), mat=cream, verts=12)

    # Reflector plates low on the front and back faces.
    for s in (-1, 1):
        for t in (-1, 1):
            k.box(f"refl{s}{t}", (0.16, 0.04, 0.10), at=(t * 0.62, s * 0.27, 0.22), mat=cream, bevel=0.01)

    # Cream discs on the two ends, marking the lifting holes.
    for s in (-1, 1):
        k.cyl(f"disc{s}", 0.07, 0.03, at=(s * 0.985, 0, 0.78), rot=(0, 90, 0), mat=cream, verts=12, bevel=0.008)
