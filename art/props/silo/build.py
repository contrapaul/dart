"""Silo: a tall round silo with a domed top, ring bands, a caged ladder up
one side (-X) and a small hatch at the foot on the front (+Y)."""
import math


def build(k):
    R = 1.6          # body radius
    TOP = 8.4        # the dome springs from here
    RISE = 1.6       # dome rise; the apex lands at z 10.0

    body = k.mat("body", k.STEEL_L, "panel", colour2=k.STEEL_D)
    trim = k.mat("trim", k.ORANGE, "painted", wear=0.4)
    steel = k.mat("steel", k.STEEL_D, "metal", axis="Z")
    conc = k.mat("footing", k.CONCRETE, "concrete", colour2=k.CONCRETE_D)

    # Footing and body. The body sinks into the footing so nothing floats.
    k.cyl("footing", 1.9, 0.45, at=(0, 0, 0.225), mat=conc, verts=24, bevel=0.04)
    k.cyl("body", R, TOP - 0.3, at=(0, 0, (TOP + 0.3) / 2), mat=body, verts=24)

    # Domed top: a half-round from the rim (R, TOP) to the apex (0, TOP+RISE),
    # closed underneath by a shallow dish hidden inside the body.
    prof = [(0.0, TOP + RISE)]
    for t in (75, 60, 45, 30, 15, 0):
        prof.append((R * math.cos(t * math.pi / 180), TOP + RISE * math.sin(t * math.pi / 180)))
    prof += [(1.45, TOP - 0.1), (0.0, TOP - 0.1)]
    k.lathe("dome", prof, at=(0, 0, 0), mat=trim, verts=24)

    # Ring bands up the body and a seam band where the dome meets it.
    for z in (2.2, 4.0, 5.8, 7.6):
        k.torus(f"band{z:.1f}", R + 0.03, 0.055, at=(0, 0, z), mat=trim, major=20, minor=6)
    k.torus("seam", R + 0.02, 0.06, at=(0, 0, TOP + 0.02), mat=trim, major=20, minor=6)

    # Caged ladder on the -X side: rails sunk slightly into the body, rungs
    # spanning both rails, hoops half buried in the wall, two outer bars.
    LX = -1.80
    for s in (-1, 1):
        k.cyl(f"rail{s}", 0.06, 7.9, at=(LX, s * 0.26, 4.45), mat=steel, verts=12)
    for i, z in enumerate((1.0, 1.75, 2.5, 3.25, 4.0, 4.75, 5.5, 6.25, 7.0, 7.75)):
        k.cyl(f"rung{i}", 0.04, 0.64, at=(LX, 0, z), rot=(90, 0, 0), mat=steel, verts=12)
    for z in (2.2, 4.2, 6.2, 8.0):
        k.torus(f"hoop{z:.1f}", 0.34, 0.035, at=(LX, 0, z), mat=steel, major=16, minor=6)
    for s in (-1, 1):
        k.cyl(f"cagebar{s}", 0.035, 6.6, at=(-2.10, s * 0.16, 4.9), mat=steel, verts=8)
    for z in (2.0, 6.6):
        for s in (-1, 1):
            k.box(f"standoff{z:.1f}{s}", (0.30, 0.08, 0.08), at=(-1.68, s * 0.26, z), mat=steel, bevel=0.015)

    # Hatch at the foot, on the front: frame sunk into the wall, door proud of
    # it, a handle and two hinges.
    k.box("hatch_frame", (0.78, 0.14, 0.98), at=(0, 1.60, 1.0), mat=steel, bevel=0.02)
    k.box("hatch_door", (0.62, 0.16, 0.82), at=(0, 1.66, 1.0), mat=trim, bevel=0.02)
    k.box("handle", (0.07, 0.10, 0.26), at=(0.20, 1.78, 1.0), mat=steel, bevel=0.015)
    for s in (-1, 1):
        k.box(f"hinge{s}", (0.10, 0.10, 0.16), at=(-0.34, 1.70, 1.0 + s * 0.25), mat=steel, bevel=0.01)

    # Anchor bolts on the footing, clear of the body.
    for i, (bx, by) in enumerate(((1.3, 1.3), (-1.3, 1.3), (1.3, -1.3), (-1.3, -1.3))):
        k.cyl(f"bolt{i}", 0.07, 0.14, at=(bx, by, 0.50), mat=steel, verts=12, bevel=0.01)
