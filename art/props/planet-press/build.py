"""Foam mould press: gunmetal frame, teal head lifted over a base mould."""


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    light = k.mat("light", k.PL_METAL_L, "metal")
    teal = k.mat("teal", k.TEAL, "painted", wear=0.2)
    purple = k.mat("purple", k.PURPLE, "painted", wear=0.2)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    foam = k.mat("foam", k.PURPLE, "foam")
    lampm = k.mat("lamp", k.SLUDGE, "glow", glow=2.5)

    k.box("foot", (3.5, 3.0, 0.4), at=(0, 0, 0.2), mat=rock, bevel=0.06)
    k.box("base", (3.2, 2.7, 0.5), at=(0, 0, 0.65), mat=panel, bevel=0.04)
    k.box("stripe", (3.24, 2.72, 0.22), at=(0, 0, 0.55), mat=stripe, bevel=0.02)
    # Mould: flat bed with a raised rim ring, foam lump in the hollow.
    k.box("mould", (2.0, 2.0, 0.45), at=(0, 0, 1.12), mat=dark, bevel=0.04)
    k.torus("mould_rim", 0.72, 0.14, at=(0, 0, 1.35), mat=light)
    k.foam_growth("foam_lump", (1.3, 1.3, 0.45), at=(0, 0, 1.22), mat=foam, seed=4)
    # Two columns at the sides.
    for s in (-1, 1):
        k.box(f"col{s}", (0.5, 0.7, 4.2), at=(s * 1.5, 0, 2.5), mat=panel, bevel=0.04)
        k.box(f"colfoot{s}", (0.5, 0.9, 0.25), at=(s * 1.5, 0, 1.02), mat=dark, bevel=0.03)
    # Top beam and end caps.
    k.box("beam", (3.5, 0.8, 0.5), at=(0, 0, 4.55), mat=dark, bevel=0.05)
    k.box("cap", (3.5, 0.8, 0.2), at=(0, 0, 4.9), mat=purple, bevel=0.04)
    # Riveted purple bands on the columns, front and back.
    for s in (-1, 1):
        for z in (1.6, 2.6, 3.6):
            k.box(f"colband{s}_{z}", (0.5, 0.76, 0.2), at=(s * 1.5, 0, z), mat=purple, bevel=0.03)
            for yy in (-1, 1):
                for xx in (-0.15, 0.15):
                    k.cyl(f"colrivet{s}_{z}_{xx}_{yy}", 0.045, 0.05, at=(s * 1.5 + xx, yy * 0.36, z), rot=(90, 0, 0), mat=light, verts=8)
    # Cross braces between columns on front and back, below the head.
    for yy in (-1, 1):
        k.box(f"brace{yy}", (2.5, 0.1, 0.14), at=(0, yy * 0.4, 2.15), rot=(0, 0, 0), mat=dark, bevel=0.02)
        k.box(f"diag{yy}", (2.5, 0.09, 0.12), at=(0, yy * 0.4, 2.15), rot=(0, 28, 0), mat=dark, bevel=0.02)
    # Control box and lime status lamp on the front (+Y), right column.
    k.box("control", (0.6, 0.22, 0.8), at=(1.5, 0.46, 1.7), mat=dark, bevel=0.03)
    k.cyl("lamp_ring", 0.18, 0.08, at=(1.5, 0.58, 2.05), rot=(90, 0, 0), mat=light, verts=16, bevel=0.02)
    k.sphere("lamp", 0.13, at=(1.5, 0.58, 2.05), mat=lampm, segments=12, scale=(1, 0.45, 1))
    for i, bx in enumerate((-0.15, 0.0, 0.15)):
        k.cyl(f"btn{i}", 0.06, 0.06, at=(1.5 + bx, 0.58, 1.85), rot=(90, 0, 0), mat=teal if i != 1 else purple, verts=10)
    # Side pipes from base up to the head, front edges of the columns.
    for s in (-1, 1):
        k.cyl(f"sidepipe{s}", 0.09, 2.4, at=(s * 1.28, 0.42, 2.4), mat=light, verts=12)
        k.cyl(f"sidepipe_ring{s}", 0.13, 0.14, at=(s * 1.28, 0.42, 3.3), mat=purple, verts=12)
    # Hazard stripe strip on the mould bed front.
    k.box("mould_stripe", (2.04, 0.06, 0.18), at=(0, 1.03, 1.05), mat=stripe, bevel=0.01)
    # Teal press head lifted above the mould, ram pointing down.
    k.box("head", (2.2, 1.6, 0.7), at=(0, 0, 3.85), mat=teal, bevel=0.06)
    k.box("headplate", (2.4, 1.8, 0.18), at=(0, 0, 3.45), mat=dark, bevel=0.03)
    k.cyl("ram", 0.28, 0.8, at=(0, 0, 3.0), mat=light, verts=16)
    # Pistons on both sides of the head.
    for s in (-1, 1):
        k.cyl(f"piston{s}", 0.18, 1.6, at=(s * 1.0, 0, 4.1), mat=light, verts=12)
        k.cyl(f"piston_collar{s}", 0.26, 0.3, at=(s * 1.0, 0, 3.55), mat=dark, verts=12)
