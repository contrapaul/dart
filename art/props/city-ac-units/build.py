"""Air conditioner units: three outdoor units stacked on a teal wall bracket
frame, fan grilles on the front (+Y), pipe runs going up the wall at the back (-Y)."""


def build(k):
    frame = k.mat("frame", k.TEAL, "painted", wear=0.3)
    body = k.mat("body", k.CREAM, "panel", colour2="#d8c9a8", wear=0.3)
    trim = k.mat("trim", k.TEAL_D, "painted")
    dark = k.mat("dark", k.INK, "plastic")
    foot = k.mat("foot", k.CONCRETE, "concrete")
    pipe = k.mat("pipe", k.STEEL, "metal")
    accent = k.mat("accent", k.ORANGE, "painted")

    # Bracket frame: two feet, two rails, a top bar, one shelf under each unit.
    for sx in (-1, 1):
        k.box(f"foot{sx}", (0.18, 0.20, 0.06), at=(sx * 0.81, -0.22, 0.03), mat=foot, bevel=0.015, segments=1)
        k.box(f"rail{sx}", (0.10, 0.09, 1.34), at=(sx * 0.85, -0.22, 0.73), mat=frame, bevel=0.012, segments=1)
    k.box("topbar", (1.80, 0.09, 0.07), at=(0, -0.22, 1.365), mat=frame, bevel=0.012, segments=1)
    shelves = (0.085, 0.495, 0.905)
    for i, z in enumerate(shelves):
        k.box(f"shelf{i}", (1.70, 0.50, 0.05), at=(0, -0.01, z), mat=frame, bevel=0.01, segments=1)

    # Three units, each with a round fan grille on the front (+Y).
    for i, z0 in enumerate((0.11, 0.52, 0.93)):
        zc = z0 + 0.18
        k.box(f"unit{i}", (1.56, 0.44, 0.36), at=(0, -0.02, zc), mat=body, bevel=0.025)
        k.cyl(f"grille{i}", 0.135, 0.03, at=(0, 0.205, zc), rot=(90, 0, 0), mat=dark, verts=14)
        k.torus(f"rim{i}", 0.13, 0.018, at=(0, 0.215, zc), rot=(90, 0, 0), mat=trim, major=14, minor=6)
        k.cyl(f"hub{i}", 0.035, 0.05, at=(0, 0.225, zc), rot=(90, 0, 0), mat=trim, verts=10)
        for a in (45, -45):
            k.box(f"spoke{i}_{a}", (0.26, 0.018, 0.024), at=(0, 0.215, zc), rot=(0, a, 0), mat=trim)
        k.box(f"valve{i}", (0.10, 0.04, 0.14), at=(0.55, 0.21, z0 + 0.26), mat=accent, bevel=0.01, segments=1)

    # Pipe runs going up the wall at the back (-Y), from the units to the top.
    k.pipe("run_a", [(-0.55, -0.20, 0.16), (-0.55, -0.28, 0.16), (-0.55, -0.28, 1.30), (-0.42, -0.28, 1.36)], 0.035, mat=pipe, joints=False)
    k.pipe("run_b", [(-0.45, -0.20, 0.52), (-0.45, -0.28, 0.52), (-0.45, -0.28, 1.30)], 0.025, mat=pipe, joints=False)
