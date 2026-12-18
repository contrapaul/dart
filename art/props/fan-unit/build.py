"""Wall fan: a big square toy fan box with a round grille and a four-blade
fan behind it. Factory family look: teal painted body, orange trim bands,
steel panel face, dark details."""


def build(k):
    body = k.mat("body", k.TEAL, "painted", wear=0.25)
    trim = k.mat("trim", k.ORANGE, "plastic")
    panel = k.mat("panel", k.STEEL, "painted", wear=0.2)
    dark = k.mat("dark", k.STEEL_D, "painted")
    blade = k.mat("blade", k.STEEL_L, "metal")

    # Base band and top cap.
    k.box("base", (1.60, 0.46, 0.12), at=(0, -0.03, 0.06), mat=trim, bevel=0.02)
    k.box("cap", (1.60, 0.46, 0.10), at=(0, -0.03, 1.55), mat=trim, bevel=0.02)

    # Front plate with a round hole cut for the fan, and a recess well in the body.
    body_ob = k.box("body", (1.54, 0.36, 1.44), at=(0, -0.07, 0.84), mat=body, bevel=0.03)
    plate = k.box("plate", (1.54, 0.06, 1.44), at=(0, 0.14, 0.84), mat=panel, bevel=0.02)
    cutter = k.cyl("cutter", 0.60, 0.30, at=(0, 0.14, 0.84), rot=(90, 0, 0), mat=panel, verts=28)
    k.cut(plate, cutter)
    well = k.cyl("well", 0.60, 0.30, at=(0, 0.03, 0.84), rot=(90, 0, 0), mat=body, verts=28)
    k.cut(body_ob, well)

    # Fan: hub and four pitched blades behind the grille.
    k.cyl("hub", 0.10, 0.14, at=(0, 0.04, 0.84), rot=(90, 0, 0), mat=dark, verts=16, bevel=0.01)
    import math
    for i in range(4):
        a = math.radians(45 + 90 * i)
        k.box(f"blade{i}", (0.50, 0.035, 0.16),
              at=(0.26 * math.cos(a), 0.04, 0.84 - 0.26 * math.sin(a)),
              rot=(25, 45 + 90 * i, 0), mat=blade, bevel=0.01)

    # Grille: rim ring, three concentric rings, eight spokes.
    k.torus("rim", 0.62, 0.045, at=(0, 0.185, 0.84), rot=(90, 0, 0), mat=trim, major=28, minor=10)
    for j, R in enumerate((0.55, 0.38, 0.21)):
        k.torus(f"ring{j}", R, 0.02, at=(0, 0.195, 0.84), rot=(90, 0, 0), mat=dark, major=24, minor=8)
    for i in range(4):
        k.box(f"spoke{i}", (1.16, 0.035, 0.05), at=(0, 0.195, 0.84),
              rot=(0, 45 * i, 0), mat=dark, bevel=0.01)

    # Bolts on the front plate corners.
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.cyl(f"bolt{sx}{sz}", 0.035, 0.04, at=(sx * 0.66, 0.18, 0.84 + sz * 0.60),
                  rot=(90, 0, 0), mat=dark, verts=12)

    # Vented side panels with louver slats, both sides.
    for s in (-1, 1):
        k.box(f"vent{s}", (0.05, 0.24, 0.90), at=(s * 0.76, -0.07, 0.84), mat=panel, bevel=0.02)
        for i, z in enumerate((0.52, 0.70, 0.88, 1.06)):
            k.box(f"slat{s}{i}", (0.04, 0.20, 0.05), at=(s * 0.775, -0.07, z), mat=dark, bevel=0.01)

    # Back door with two hinges and a handle.
    k.box("door", (1.20, 0.03, 1.20), at=(0, -0.245, 0.84), mat=panel, bevel=0.02)
    for s in (-1, 1):
        k.box(f"hinge{s}", (0.07, 0.04, 0.16), at=(0.55, -0.25, 0.84 + s * 0.35), mat=dark, bevel=0.01)
    k.box("handle", (0.05, 0.03, 0.24), at=(-0.48, -0.255, 0.84), mat=dark, bevel=0.015)
