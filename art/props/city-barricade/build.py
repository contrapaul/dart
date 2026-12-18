"""Street barricade: a toppled vending machine, crates on a pallet, a bench
on its side, cones and a road barrier, piled in a line, about cover height."""


def build(k):
    import math
    vend = k.mat("vend", k.RED, "painted", wear=0.3)
    wood = k.mat("wood", k.WOOD, "wood", colour2=k.WOOD_D)
    conc = k.mat("conc", k.CONCRETE, "concrete")
    orange = k.mat("orange", k.ORANGE, "plastic")
    steel = k.mat("steel", k.STEEL, "metal")

    # Toppled vending machine, lying along X, display face up toward +Y.
    k.box("vend_body", (1.7, 0.9, 0.75), at=(-1.6, 0.0, 0.375), mat=vend, bevel=0.03)

    # Pallet under the crate stack.
    k.box("pallet", (0.95, 0.8, 0.09), at=(-0.3, -0.15, 0.045), mat=wood, bevel=0.01)
    # Two crates, the top one turned a little.
    k.box("crate1", (0.72, 0.72, 0.72), at=(-0.3, -0.1, 0.45), rot=(0, 0, 12), mat=wood, bevel=0.02)
    k.box("crate2", (0.6, 0.6, 0.6), at=(-0.3, -0.1, 1.11), rot=(0, 0, -9), mat=wood, bevel=0.02)

    # Bench on its side: seat slab standing vertical, slats face +Y.
    k.box("bench_seat", (1.5, 0.5, 0.13), at=(0.85, 0.15, 0.32), rot=(90, 0, 0), mat=wood, bevel=0.015)
    for i, x in enumerate((0.2, 1.5)):
        k.box(f"bench_leg{i}", (0.12, 0.5, 0.07), at=(x, 0.15, 0.035), mat=steel, bevel=0.01)

    # Road barrier at the right end.
    k.box("barrier", (0.9, 0.45, 0.9), at=(2.0, 0.05, 0.45), mat=conc, bevel=0.04)

    # Traffic cones: one on the ground front, one on top of the crate stack.
    k.cyl("cone1", 0.22, 0.42, at=(1.72, 0.52, 0.21), mat=orange, r2=0.06, verts=16, bevel=0.01)
    k.cyl("cone2", 0.18, 0.34, at=(-0.3, -0.1, 1.58), mat=orange, r2=0.05, verts=16, bevel=0.01)

    # A broken concrete chunk behind the bench, fills the depth.
    k.box("chunk", (0.55, 0.45, 0.45), at=(1.1, -0.55, 0.225), mat=conc, bevel=0.05)

    # Crate frames: corner posts and top and bottom rails, matching each turn.
    for tag, s, cz, rz in (("c1", 0.72, 0.45, 12), ("c2", 0.6, 1.11, -9)):
        cx, cy = -0.3, -0.1
        a = rz * math.pi / 180
        h = s / 2 - 0.04
        for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            px = cx + sx * h * math.cos(a) - sy * h * math.sin(a)
            py = cy + sx * h * math.sin(a) + sy * h * math.cos(a)
            k.box(f"{tag}post{i}", (0.08, 0.08, s), at=(px, py, cz), rot=(0, 0, rz), mat=wood, bevel=0.01)
        for lvl, z in enumerate((cz - h, cz + h)):
            for i, sgn in enumerate((-1, 1)):
                rx_ = cx - sgn * h * math.sin(a)
                ry_ = cy + sgn * h * math.cos(a)
                k.box(f"{tag}rx{i}{lvl}", (s, 0.08, 0.08), at=(rx_, ry_, z), rot=(0, 0, rz), mat=wood, bevel=0.01)
                ry2 = cy + sgn * h * math.sin(a)
                rx2 = cx + sgn * h * math.cos(a)
                k.box(f"{tag}ry{i}{lvl}", (0.08, s, 0.08), at=(rx2, ry2, z), rot=(0, 0, rz), mat=wood, bevel=0.01)

    # Bench slats: three dark strips on the seat face.
    slat = k.mat("slat", k.WOOD_D, "wood")
    for i, z in enumerate((0.17, 0.32, 0.47)):
        k.box(f"slat{i}", (1.4, 0.03, 0.07), at=(0.85, 0.235, z), mat=slat, bevel=0.008)

    # Vending machine face: cream backing, glowing display, door handle, kick plate.
    cream = k.mat("cream", k.CREAM, "plastic")
    glow = k.mat("glowdisp", k.CORE, "glow", glow=2)
    k.box("vend_back", (1.37, 0.04, 0.54), at=(-1.6, 0.46, 0.45), mat=cream, bevel=0.01)
    k.box("vend_glow", (1.25, 0.05, 0.42), at=(-1.6, 0.47, 0.45), mat=glow, bevel=0.01)
    k.box("vend_handle", (0.07, 0.06, 0.34), at=(-0.88, 0.47, 0.45), mat=steel, bevel=0.01)
    k.box("vend_kick", (1.6, 0.05, 0.12), at=(-1.6, 0.46, 0.09), mat=steel, bevel=0.01)
    # Vent strips on the back face (-Y).
    for i, z in enumerate((0.2, 0.38, 0.56)):
        k.box(f"vend_vent{i}", (1.2, 0.04, 0.06), at=(-1.6, -0.46, z), mat=steel, bevel=0.008)

    # Barrier: hazard stripe band and a cream cap.
    hz = k.mat("hazard", k.ORANGE, "stripes", colour2=k.INK, axis="Y")
    k.box("barrier_band", (0.94, 0.49, 0.2), at=(2.0, 0.05, 0.6), mat=hz, bevel=0.01)
    k.box("barrier_cap", (0.92, 0.47, 0.07), at=(2.0, 0.05, 0.9), mat=cream, bevel=0.015)

    # Cone bands and square bases.
    for tag, x, y, zb, r1, r2 in (("c1", 1.72, 0.52, 0.0, 0.22, 0.06), ("c2", -0.3, -0.1, 1.41, 0.18, 0.05)):
        k.box(f"{tag}base", (r1 * 1.9, r1 * 1.9, 0.05), at=(x, y, zb + 0.025), mat=orange, bevel=0.01)
        k.torus(f"{tag}band1", r1 * 0.68, 0.022, at=(x, y, zb + 0.16), mat=cream, major=16, minor=8)
        k.torus(f"{tag}band2", r1 * 0.45, 0.02, at=(x, y, zb + 0.28), mat=cream, major=16, minor=8)

    # Two spilled cans near the machine.
    can1 = k.mat("can1", k.LIME, "metal")
    can2 = k.mat("can2", k.TEAL, "metal")
    k.cyl("can_a", 0.05, 0.13, at=(-0.55, 0.58, 0.05), rot=(0, 90, 0), mat=can1, verts=12)
    k.cyl("can_b", 0.05, 0.13, at=(-0.35, 0.62, 0.05), rot=(90, 0, 30), mat=can2, verts=12)
