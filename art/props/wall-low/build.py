"""Low wall: 4.0 x 0.4 x 1.2 m cover-height wall, wall-4m family style.
Panelled concrete core, dark skirting band with a teal cap strip at the bottom,
orange cap stone on top, three steel pilasters with bolt heads on both faces."""


def build(k):
    wall = k.mat("wall", k.CONCRETE, "panel", colour2=k.CONCRETE_D)
    skirt = k.mat("skirt", k.STEEL_D, "painted", wear=0.4)
    cap = k.mat("cap", k.TEAL, "painted")
    trim = k.mat("trim", k.ORANGE, "painted", wear=0.3)
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.STEEL_L, "metal")

    # Core slab: full catalogue size, front/back faces recessed for the bands.
    k.box("core", (4.0, 0.32, 1.2), at=(0, 0, 0.6), mat=wall, bevel=0.02)
    # Darker skirting band at the bottom, full depth so it reads on both sides.
    k.box("skirt", (4.0, 0.4, 0.28), at=(0, 0, 0.14), mat=skirt, bevel=0.02)
    # Thin teal cap strip on top of the skirting.
    k.box("capstrip", (4.0, 0.4, 0.07), at=(0, 0, 0.315), mat=cap, bevel=0.01)
    # Orange cap stone on top.
    k.box("capstone", (4.0, 0.4, 0.18), at=(0, 0, 1.11), mat=trim, bevel=0.03)
    # Three pilasters, from the cap strip up to the cap stone.
    for x in (-1.9, 0.0, 1.9):
        k.box(f"pilaster{x:+.1f}", (0.2, 0.36, 0.67), at=(x, 0, 0.685), mat=steel, bevel=0.02)
    # Bolt heads on the front (+Y) and back (-Y) faces of each pilaster,
    # staying inside the 0.4 m depth.
    for x in (-1.9, 0.0, 1.9):
        for y, ry in ((0.17, (90, 0, 0)), (-0.17, (90, 0, 0))):
            for z in (0.55, 0.85):
                k.cyl(f"bolt{x:+.1f}_{y:+.2f}_{z:.2f}", 0.035, 0.06, at=(x, y, z),
                      rot=ry, mat=bolt, verts=12)
