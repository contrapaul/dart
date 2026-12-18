"""Horizontal tank: a capsule barrel lying along X on two saddles,
with a top hatch, a front gauge and a rear nozzle valve (Factory look)."""


def build(k):
    body = k.mat("body", k.TEAL, "painted", wear=0.25)
    trim = k.mat("trim", k.ORANGE, "plastic")
    dark = k.mat("dark", k.STEEL_D, "painted")
    metal = k.mat("metal", k.STEEL, "metal")
    face = k.mat("face", k.CREAM, "plastic")
    red = k.mat("needle", k.RED, "plastic")

    CZ = 1.28   # height of the barrel axis
    R = 0.9     # barrel radius

    # Barrel: lathe profile spun round Z, then laid along X.
    # Hemispherical end caps (r 0.9, centres at x +-1.1) plus a 2.2 m straight section.
    prof = [(0, -2.0), (0.45, -1.879), (0.779, -1.55), (0.9, -1.1),
            (0.9, 1.1), (0.779, 1.55), (0.45, 1.879), (0, 2.0)]
    k.lathe("body", prof, at=(0, 0, CZ), rot=(0, 90, 0), mat=body, verts=32)

    # Weld bands where the end caps meet the barrel.
    for s in (-1, 1):
        k.torus(f"band{s}", 0.92, 0.05, at=(s * 1.1, 0, CZ), rot=(0, 90, 0),
                mat=trim, major=28, minor=10)

    # Bosses on the end caps.
    for s in (-1, 1):
        k.cyl(f"endboss{s}", 0.16, 0.08, at=(s * 1.98, 0, CZ), rot=(0, 90, 0),
              mat=metal, verts=16, bevel=0.015)

    # Two saddle supports: base plate, cradle block cut to the barrel, corner bolts.
    for s in (-1, 1):
        x = s * 0.85
        k.box(f"base{s}", (0.7, 1.8, 0.12), at=(x, 0, 0.06), mat=dark, bevel=0.02)
        cradle = k.box(f"cradle{s}", (0.45, 1.6, 0.6), at=(x, 0, 0.42), mat=dark, bevel=0.02)
        cutter = k.cyl(f"cut{s}", 0.91, 0.7, at=(x, 0, CZ), rot=(0, 90, 0), mat=dark)
        k.cut(cradle, cutter)
        for bx in (-1, 1):
            for by in (-1, 1):
                k.cyl(f"bolt{s}{bx}{by}", 0.04, 0.08, at=(x + bx * 0.28, by * 0.82, 0.14),
                      mat=metal, verts=12, bevel=0.008)

    # Hatch on top: boss, lid, handle bar.
    k.cyl("hatchboss", 0.34, 0.14, at=(-0.4, 0, 2.19), mat=dark, verts=24, bevel=0.02)
    k.cyl("hatchlid", 0.27, 0.09, at=(-0.4, 0, 2.29), mat=trim, verts=24, bevel=0.02)
    k.box("hatchhandle", (0.3, 0.08, 0.05), at=(-0.4, 0, 2.36), mat=dark, bevel=0.01)

    # Gauge on the front (+Y): stem, body, cream face, rim, needle.
    k.cyl("g_stem", 0.055, 0.2, at=(0.55, 0.92, 1.42), rot=(90, 0, 0), mat=metal, verts=12)
    k.cyl("g_body", 0.15, 0.09, at=(0.55, 1.01, 1.42), rot=(90, 0, 0), mat=dark, verts=16, bevel=0.012)
    k.cyl("g_face", 0.12, 0.02, at=(0.55, 1.065, 1.42), rot=(90, 0, 0), mat=face, verts=16)
    k.torus("g_rim", 0.135, 0.022, at=(0.55, 1.06, 1.42), rot=(90, 0, 0), mat=metal, major=20, minor=8)
    k.box("g_needle", (0.025, 0.015, 0.11), at=(0.565, 1.078, 1.435), rot=(0, 40, 0), mat=red, bevel=0.004)

    # Nozzle and valve knob on the back (-Y).
    k.cyl("n_stub", 0.085, 0.16, at=(-0.55, -0.94, CZ), rot=(90, 0, 0), mat=metal, verts=12)
    k.cyl("n_flange", 0.125, 0.04, at=(-0.55, -1.035, CZ), rot=(90, 0, 0), mat=dark, verts=16, bevel=0.01)
    k.sphere("n_knob", 0.05, at=(-0.55, -1.04, CZ + 0.1), mat=red, segments=8)
