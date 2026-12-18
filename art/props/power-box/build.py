"""Power box: a standing electrical cabinet with two doors, vent slats,
a triangle warning plate and a conduit pipe into the floor."""


def build(k):
    body = k.mat("body", k.TEAL, "painted", wear=0.25)
    trim = k.mat("trim", k.ORANGE, "plastic")
    panel = k.mat("panel", k.STEEL, "painted", wear=0.2)
    dark = k.mat("dark", k.STEEL_D, "painted")
    metal = k.mat("metal", k.STEEL, "metal")

    # Plinth, body, cap. Body z 0.10 to 1.30, cap to 1.40.
    k.box("plinth", (0.80, 0.40, 0.10), at=(0, 0, 0.05), mat=dark, bevel=0.02)
    k.box("body", (0.72, 0.34, 1.20), at=(0, 0, 0.70), mat=body, bevel=0.03)
    k.box("cap", (0.78, 0.40, 0.10), at=(0, 0, 1.35), mat=trim, bevel=0.02)

    # Two doors on the front (+Y), z 0.16 to 1.08.
    for s in (-1, 1):
        x = s * 0.18
        k.box(f"door{s}", (0.33, 0.035, 0.92), at=(x, 0.1875, 0.62), mat=panel, bevel=0.015)
        # Hinge on the outer edge, handle by the middle gap.
        k.box(f"hinge{s}", (0.05, 0.045, 0.13), at=(s * 0.32, 0.20, 0.98), mat=dark, bevel=0.01)
        k.box(f"handle{s}", (0.04, 0.035, 0.16), at=(s * 0.055, 0.2125, 0.62), mat=dark, bevel=0.01)
        # Two vent slats low on each door.
        for i, z in enumerate((0.30, 0.40)):
            k.box(f"slat{s}{i}", (0.22, 0.03, 0.04), at=(x, 0.21, z), mat=dark, bevel=0.008)

    # Warning plate: a plain triangle above the doors, on the front.
    k.prism("warn", [(-0.085, -0.075), (0.085, -0.075), (0, 0.085)], 0.03,
            at=(0, 0.185, 1.17), mat=trim, bevel=0.005)

    # Conduit pipe: out of the body back, down the back, into the floor.
    k.pipe("conduit", [(0.20, -0.10, 0.90), (0.20, -0.21, 0.90), (0.20, -0.21, 0.04)],
           0.032, mat=metal, verts=12)
    k.cyl("flange", 0.05, 0.05, at=(0.20, -0.21, 0.025), mat=dark, verts=12, bevel=0.008)
