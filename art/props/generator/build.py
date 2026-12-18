"""Generator: a boxy toy generator on skids: vented sides, exhaust stack,
control panel with knobs and a glowing lime lamp."""


def build(k):
    body = k.mat("body", k.TEAL, "painted", wear=0.25)
    trim = k.mat("trim", k.ORANGE, "plastic")
    panel = k.mat("panel", k.STEEL, "painted", wear=0.2)
    dark = k.mat("dark", k.STEEL_D, "painted")
    metal = k.mat("metal", k.STEEL, "metal")
    lamp = k.mat("lamp", k.LIME_L, "plastic", glow=4)
    knob = k.mat("knob", k.RED, "plastic")

    # Skids and cross members.
    for s in (-1, 1):
        k.box(f"skid{s}", (2.0, 0.22, 0.12), at=(0, s * 0.42, 0.06), mat=dark, bevel=0.02)
    for s in (-1, 1):
        k.box(f"cross{s}", (0.16, 0.64, 0.10), at=(s * 0.7, 0, 0.05), mat=dark, bevel=0.015)

    # Body, base band, top cap.
    k.box("body", (1.9, 1.05, 1.0), at=(0, 0, 0.61), mat=body, bevel=0.03)
    k.box("baseband", (1.96, 1.11, 0.12), at=(0, 0, 0.19), mat=trim, bevel=0.02)
    k.box("cap", (2.0, 1.15, 0.08), at=(0, 0, 1.14), mat=trim, bevel=0.02)

    # Vented side panels: recessed panel with four louver slats, both sides.
    for s in (-1, 1):
        k.box(f"vent{s}", (0.06, 0.8, 0.64), at=(s * 0.96, 0, 0.62), mat=panel, bevel=0.02)
        for i, z in enumerate((0.40, 0.55, 0.70, 0.85)):
            k.box(f"slat{s}{i}", (0.04, 0.68, 0.05), at=(s * 0.98, 0, z), mat=dark, bevel=0.01)

    # Exhaust stack on the cap: flange, pipe, rim.
    ex = (-0.55, -0.15)
    k.cyl("exh_flange", 0.15, 0.06, at=(ex[0], ex[1], 1.20), mat=dark, verts=16, bevel=0.01)
    k.cyl("exh_pipe", 0.10, 0.15, at=(ex[0], ex[1], 1.30), mat=metal, verts=16)
    k.cyl("exh_rim", 0.135, 0.03, at=(ex[0], ex[1], 1.385), mat=dark, verts=16, bevel=0.01)

    # Control panel on the front (+Y): plate, three knobs, glowing lamp.
    k.box("ctl", (0.75, 0.07, 0.5), at=(0.45, 0.535, 0.72), mat=panel, bevel=0.02)
    for i, x in enumerate((0.42, 0.58, 0.74)):
        k.cyl(f"knob{i}", 0.045, 0.04, at=(x, 0.58, 0.62), rot=(90, 0, 0), mat=knob, verts=12)
    k.cyl("lamp", 0.06, 0.03, at=(0.18, 0.58, 0.80), rot=(90, 0, 0), mat=lamp, verts=12)

    # Back door (-Y): panel, two hinges, handle.
    k.box("door", (0.9, 0.06, 0.8), at=(0, -0.545, 0.60), mat=panel, bevel=0.02)
    for s in (-1, 1):
        k.box(f"hinge{s}", (0.07, 0.05, 0.16), at=(0.40, -0.56, 0.60 + s * 0.18), mat=dark, bevel=0.01)
    k.box("handle", (0.05, 0.04, 0.24), at=(-0.34, -0.58, 0.60), mat=dark, bevel=0.015)

    # Bolts on the front corners.
    for sx in (-1, 1):
        for z in (0.28, 1.02):
            k.cyl(f"bolt{sx}{z:.2f}", 0.035, 0.04, at=(sx * 0.85, 0.54, z), rot=(90, 0, 0), mat=dark, verts=12)
