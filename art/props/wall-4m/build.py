"""Wall 4 m: a straight modular factory wall, 4.0 x 0.4 x 4.5 m.
Panelled concrete core, darker skirting band at the bottom with a teal cap
strip, orange trim band at the top, three steel pilasters with bolt heads."""


def build(k):
    wall = k.mat("wall", k.CONCRETE, "panel", colour2=k.CONCRETE_D)
    skirt = k.mat("skirt", k.STEEL_D, "painted", wear=0.4)
    cap = k.mat("cap", k.TEAL, "painted")
    trim = k.mat("trim", k.ORANGE, "painted")
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.STEEL_L, "metal")

    # Core slab: full catalogue size, front/back faces recessed for the bands.
    k.box("core", (4.0, 0.32, 4.5), at=(0, 0, 2.25), mat=wall, bevel=0.02)
    # Darker skirting band at the bottom, full depth so it reads on both sides.
    k.box("skirt", (4.0, 0.4, 0.5), at=(0, 0, 0.25), mat=skirt, bevel=0.02)
    # Thin teal cap strip on top of the skirting.
    k.box("capstrip", (4.0, 0.4, 0.08), at=(0, 0, 0.54), mat=cap, bevel=0.01)
    # Orange trim band at the top.
    k.box("trim", (4.0, 0.4, 0.3), at=(0, 0, 4.35), mat=trim, bevel=0.02)
    # Three pilasters, from the cap strip up to the trim band.
    for x in (-1.9, 0.0, 1.9):
        k.box(f"pilaster{x:+.1f}", (0.2, 0.36, 3.62), at=(x, 0, 2.39), mat=steel, bevel=0.02)
    # Bolt heads on the front (+Y) face of each pilaster, staying inside 0.4 m deep.
    for x in (-1.9, 0.0, 1.9):
        for z in (1.2, 2.4, 3.6):
            k.cyl(f"bolt{x:+.1f}_{z:.1f}", 0.035, 0.06, at=(x, 0.17, z),
                  rot=(90, 0, 0), mat=bolt, verts=12)
