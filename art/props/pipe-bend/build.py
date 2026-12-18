"""Pipe junction: pipes rise from a concrete pad, bend into a valve box,
one pipe leaves the top towards the front; flanges at every joint."""


def build(k):
    pad_m = k.mat("pad", k.CONCRETE, "concrete")
    body_m = k.mat("body", k.ORANGE, "panel", colour2=k.ORANGE_D)
    pipe_m = k.mat("pipe", k.TEAL, "painted")
    steel = k.mat("steel", k.STEEL, "metal")
    red = k.mat("wheel", k.RED, "plastic")

    # Base: concrete pad, steel plate under the box.
    k.box("pad", (1.94, 1.90, 0.22), at=(0, 0, 0.11), mat=pad_m, bevel=0.03)
    k.box("plate", (1.16, 1.16, 0.06), at=(0, 0, 0.25), mat=steel, bevel=0.015, segments=1)

    # Valve box with a cap and corner bolts.
    k.box("body", (1.00, 1.00, 0.86), at=(0, 0, 0.71), mat=body_m, bevel=0.04)
    k.box("cap", (1.14, 1.14, 0.08), at=(0, 0, 1.18), mat=body_m, bevel=0.02, segments=1)
    for i, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        k.cyl(f"capbolt{i}", 0.04, 0.07, at=(sx * 0.47, sy * 0.47, 1.245),
              mat=steel, verts=8, bevel=0.008, segments=1)

    # Front (+Y): valve stem and a red handwheel.
    k.cyl("boss", 0.10, 0.12, at=(0, 0.54, 0.71), rot=(90, 0, 0), mat=steel, verts=12, bevel=0.01, segments=1)
    k.cyl("stem", 0.05, 0.30, at=(0, 0.73, 0.71), rot=(90, 0, 0), mat=steel, verts=10)
    k.cyl("hub", 0.075, 0.10, at=(0, 0.86, 0.71), rot=(90, 0, 0), mat=red, verts=12)
    k.torus("wheel", 0.20, 0.05, at=(0, 0.86, 0.71), rot=(90, 0, 0), mat=red)
    for i, a in enumerate((0, 60, 120)):
        k.box(f"spoke{i}", (0.38, 0.05, 0.06), at=(0, 0.86, 0.71), rot=(0, a, 0),
              mat=red, bevel=0.01, segments=1)

    # Back (-Y): steel access panel with hinges.
    k.box("backpanel", (0.56, 0.05, 0.56), at=(0, -0.525, 0.71), mat=steel, bevel=0.015, segments=1)
    k.box("hinge0", (0.07, 0.08, 0.14), at=(0.30, -0.535, 0.55), mat=steel, bevel=0.01, segments=1)
    k.box("hinge1", (0.07, 0.08, 0.14), at=(0.30, -0.535, 0.87), mat=steel, bevel=0.01, segments=1)

    # Pipes: two rise from the pad and bend into the box sides at z 0.68;
    # one leaves the cap and bends towards the front (+Y).
    k.pipe("pipeA", [(-0.78, -0.25, 0.16), (-0.78, -0.25, 0.68), (-0.45, -0.25, 0.68)], 0.13, pipe_m)
    k.pipe("pipeB", [(0.78, -0.25, 0.16), (0.78, -0.25, 0.68), (0.45, -0.25, 0.68)], 0.13, pipe_m)
    k.pipe("pipeC", [(0.10, 0.00, 1.20), (0.10, 0.00, 1.80), (0.10, 0.62, 1.80)], 0.13, pipe_m)

    # Flanges at the joints.
    k.cyl("flangeA", 0.22, 0.11, at=(-0.78, -0.25, 0.275), mat=steel, verts=16, bevel=0.015)
    k.cyl("flangeB", 0.22, 0.11, at=(0.78, -0.25, 0.275), mat=steel, verts=16, bevel=0.015)
    k.cyl("flangeAw", 0.24, 0.08, at=(-0.53, -0.25, 0.68), rot=(0, 90, 0), mat=steel, verts=16, bevel=0.015)
    k.cyl("flangeBw", 0.24, 0.08, at=(0.53, -0.25, 0.68), rot=(0, 90, 0), mat=steel, verts=16, bevel=0.015)
    k.cyl("flangeC1", 0.20, 0.10, at=(0.10, 0.00, 1.25), mat=steel, verts=16, bevel=0.015)
    k.cyl("flangeC2", 0.20, 0.08, at=(0.10, 0.63, 1.80), rot=(90, 0, 0), mat=steel, verts=16, bevel=0.015)

    # Bolts around the two wall flanges.
    n = 0
    for sx in (-1, 1):
        for dy, dz in ((-0.13, -0.13), (-0.13, 0.13), (0.13, -0.13), (0.13, 0.13)):
            k.cyl(f"fbolt{n}", 0.03, 0.06, at=(sx * 0.585, -0.25 + dy, 0.68 + dz),
                  rot=(0, 90, 0), mat=steel, verts=8, bevel=0.006, segments=1)
            n += 1
