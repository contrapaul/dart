"""Square pillar: 0.8 x 0.8 x 4.5 m column, wall-4m family look.
Wide dark skirting base with a teal cap strip, panelled concrete shaft
split by a teal band, steel corner pilasters and a front pilaster with
bolt heads, orange trim band and a wider two-step cap."""


def build(k):
    wall = k.mat("wall", k.CONCRETE, "panel", colour2=k.CONCRETE_D)
    skirt = k.mat("skirt", k.STEEL_D, "painted", wear=0.4)
    cap = k.mat("cap", k.TEAL, "painted")
    trim = k.mat("trim", k.ORANGE, "painted")
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.STEEL_L, "metal")

    # Wide base: dark skirting block, then a thin teal cap strip on top.
    k.box("base", (0.8, 0.8, 0.5), at=(0, 0, 0.25), mat=skirt, bevel=0.02)
    k.box("capstrip", (0.8, 0.8, 0.08), at=(0, 0, 0.54), mat=cap, bevel=0.01)
    # Panelled shaft in two drums, split by a teal band at mid height.
    k.box("shaft_lo", (0.6, 0.6, 1.72), at=(0, 0, 1.44), mat=wall, bevel=0.02)
    k.box("midband", (0.62, 0.62, 0.06), at=(0, 0, 2.33), mat=cap, bevel=0.01)
    k.box("shaft_hi", (0.6, 0.6, 1.72), at=(0, 0, 3.22), mat=wall, bevel=0.02)
    # Orange trim band, then a wider two-step cap (teal slab, concrete top).
    k.box("trim", (0.68, 0.68, 0.22), at=(0, 0, 4.19), mat=trim, bevel=0.02)
    k.box("cap_lo", (0.8, 0.8, 0.12), at=(0, 0, 4.36), mat=cap, bevel=0.02)
    k.box("cap_hi", (0.64, 0.64, 0.08), at=(0, 0, 4.46), mat=wall, bevel=0.01)
    # Four steel corner pilasters running the full shaft height.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"pilaster{sx:+d}{sy:+d}", (0.12, 0.12, 3.5),
                  at=(sx * 0.27, sy * 0.27, 2.33), mat=steel, bevel=0.015)
    # Front pilaster on the +Y face with three bolt heads, flush at y 0.40.
    k.box("pilaster_front", (0.2, 0.06, 3.5), at=(0, 0.33, 2.33), mat=steel, bevel=0.01)
    for z in (1.1, 2.3, 3.5):
        k.cyl(f"bolt_{z:.1f}", 0.035, 0.06, at=(0, 0.37, z),
              rot=(90, 0, 0), mat=bolt, verts=12)
