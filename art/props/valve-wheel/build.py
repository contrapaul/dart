"""Valve wheel: a pipe standing up from the floor with a big red valve wheel on the front."""
import math


def build(k):
    conc = k.mat("conc", k.CONCRETE, "concrete")
    teal = k.mat("teal", k.TEAL, "painted")
    steel = k.mat("steel", k.STEEL, "metal")
    red = k.mat("red", k.RED, "painted")
    rubber = k.mat("rubber", k.CHARCOAL, "rubber")

    # Floor pad and base flange.
    k.cyl("pad", 0.26, 0.08, at=(0, 0, 0.04), mat=conc, verts=12, bevel=0.015)
    k.cyl("base_flange", 0.23, 0.06, at=(0, 0, 0.11), mat=steel, verts=12, bevel=0.01)
    # The pipe itself, with a trim band low down.
    k.cyl("pipe", 0.14, 1.12, at=(0, 0, 0.64), mat=teal, verts=14, bevel=0.02)
    k.cyl("band", 0.155, 0.07, at=(0, 0, 0.35), mat=red, verts=14, bevel=0.01)
    # Top flange and cap.
    k.cyl("top_flange", 0.21, 0.06, at=(0, 0, 1.15), mat=steel, verts=12, bevel=0.01)
    k.cyl("cap", 0.16, 0.08, at=(0, 0, 1.23), mat=steel, verts=12, bevel=0.015)
    # Valve body on the pipe, gland nut and stem out the front (+Y).
    k.cyl("valve_body", 0.19, 0.26, at=(0, 0, 0.78), mat=teal, verts=12, bevel=0.02)
    k.cyl("gland", 0.085, 0.08, at=(0, 0.20, 0.78), rot=(90, 0, 0), mat=steel, verts=6, bevel=0.008)
    k.cyl("stem", 0.05, 0.26, at=(0, 0.18, 0.78), rot=(90, 0, 0), mat=steel, verts=10)
    # The wheel: rim, four spokes, hub, and rubber grips on the rim.
    k.torus("rim", 0.33, 0.045, at=(0, 0.33, 0.78), rot=(90, 0, 0), mat=red, major=20, minor=8)
    for i, a in enumerate((0, 90, 180, 270)):
        dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.cyl(f"spoke{i}", 0.032, 0.24, at=(0.175 * dx, 0.33, 0.78 + 0.175 * dz),
              rot=(0, 90, 0) if a in (0, 180) else (0, 0, 0), mat=red, verts=8)
    k.cyl("hub", 0.085, 0.08, at=(0, 0.315, 0.78), rot=(90, 0, 0), mat=red, verts=12, bevel=0.01)
    for i, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        k.cyl(f"grip{i}", 0.035, 0.09, at=(0.233 * sx, 0.34, 0.78 + 0.233 * sz),
              rot=(90, 0, 0), mat=rubber, verts=8)
