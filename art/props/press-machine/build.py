"""Press machine: a big toy-factory press. Heavy concrete base, teal frame with
wedge braces, piston head over a steel bed, rubber hoses, hazard bands,
glowing lamps and a little control box on the front."""


def build(k):
    body = k.mat("body", k.TEAL, "painted")
    base = k.mat("base", k.CONCRETE, "concrete", wear=0.3)
    steel = k.mat("steel", k.STEEL_L, "metal", axis="Z")
    hazard = k.mat("hazard", k.ORANGE, "stripes")
    glow = k.mat("glow", k.ORANGE, "glow", glow=2.5)
    hose = k.mat("hose", k.CHARCOAL, "rubber")

    # Base and bed.
    k.box("base", (3.0, 2.5, 0.5), at=(0, 0, 0.25), mat=base, bevel=0.04)
    k.box("hazfront", (2.9, 0.1, 0.24), at=(0, 1.22, 0.38), mat=hazard, bevel=0.01)
    k.box("bed", (1.5, 1.2, 0.16), at=(0, 0.05, 0.58), mat=steel, bevel=0.02)
    k.box("anvil", (0.55, 0.55, 0.22), at=(0, 0.05, 0.77), mat=steel, bevel=0.02)
    k.box("rearpanel", (1.3, 0.07, 0.28), at=(0, -1.23, 0.26), mat=steel, bevel=0.01)

    # Frame: two columns, wedge braces behind them, trim bands.
    for s in (-1, 1):
        k.box(f"col{s}", (0.5, 0.7, 2.8), at=(s * 1.1, -0.35, 1.9), mat=body, bevel=0.03)
        k.wedge(f"wedge{s}", (0.44, 0.5, 0.9), at=(s * 1.1, -0.95, 0.95), mat=body, bevel=0.02)
        k.box(f"band{s}a", (0.56, 0.76, 0.14), at=(s * 1.1, -0.35, 0.72), mat=steel, bevel=0.01)
        k.box(f"band{s}b", (0.56, 0.76, 0.14), at=(s * 1.1, -0.35, 3.08), mat=steel, bevel=0.01)
        for z in (1.2, 2.0, 2.8):
            k.cyl(f"bolt{s}{z:.1f}", 0.05, 0.06, at=(s * 1.1, 0.01, z), rot=(90, 0, 0), mat=steel, verts=12)

    # Top beam with a hazard band, vents behind, lamps in front.
    k.box("beam", (3.0, 1.2, 0.7), at=(0, -0.15, 3.65), mat=body, bevel=0.04)
    k.box("hazbeam", (2.0, 0.08, 0.22), at=(0, 0.47, 3.65), mat=hazard, bevel=0.01)
    for i, z in enumerate((3.52, 3.65, 3.78)):
        k.box(f"vent{i}", (0.6, 0.06, 0.07), at=(0, -0.78, z), mat=steel, bevel=0.005)
    for s in (-1, 1):
        k.sphere(f"lamp{s}", 0.1, at=(s * 1.25, 0.5, 3.65), mat=glow, segments=12)

    # Piston: flange, housing, collar, rod, head, ram: head over the bed.
    k.cyl("flange", 0.42, 0.12, at=(0, 0.05, 3.24), mat=body, verts=24, bevel=0.02)
    k.cyl("housing", 0.32, 0.7, at=(0, 0.05, 2.95), mat=steel, verts=24, bevel=0.02)
    k.cyl("collar", 0.4, 0.16, at=(0, 0.05, 2.68), mat=body, verts=24, bevel=0.02)
    k.cyl("rod", 0.1, 1.25, at=(0, 0.05, 2.075), mat=steel, verts=16)
    k.cyl("head", 0.48, 0.3, at=(0, 0.05, 1.35), mat=steel, verts=24, bevel=0.02)
    k.cyl("ram", 0.26, 0.25, at=(0, 0.05, 1.075), mat=body, verts=24, r2=0.2, bevel=0.01)

    # Hoses: one down the front-right side, one round the back-left, onto the base.
    k.pipe("hoseR", [(0.32, 0.05, 2.75), (0.9, 0.45, 2.3), (1.3, 0.55, 1.3), (1.2, 0.4, 0.55)], 0.06, mat=hose, verts=12)
    k.pipe("hoseL", [(-0.32, 0.05, 2.75), (-0.9, -0.5, 2.3), (-1.35, -0.95, 1.5), (-1.42, -0.5, 0.55)], 0.06, mat=hose, verts=12)

    # Control box on the front of the base: glowing screen and two buttons.
    k.box("ctrl", (0.5, 0.35, 0.9), at=(1.0, 0.9, 0.95), mat=body, bevel=0.02)
    k.box("screen", (0.32, 0.05, 0.22), at=(1.0, 1.09, 1.18), mat=glow, bevel=0.01)
    k.cyl("btn1", 0.055, 0.06, at=(0.88, 1.09, 0.85), rot=(90, 0, 0), mat=glow, verts=12)
    k.cyl("btn2", 0.055, 0.06, at=(1.12, 1.09, 0.85), rot=(90, 0, 0), mat=steel, verts=12)
