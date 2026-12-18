"""Broken wall: a 4.0 x 0.4 x 3.5 m wall with a jagged, stepped broken top
(3.5 m down to 1.2 m) and loose rubble chunks at the foot.
Same set language as wall-4m: panelled concrete, dark skirting with a teal
cap strip, orange trim on the intact end, steel pilasters with bolt heads."""


def build(k):
    wall = k.mat("wall", k.CONCRETE, "panel", colour2=k.CONCRETE_D)
    skirt = k.mat("skirt", k.STEEL_D, "painted", wear=0.4)
    cap = k.mat("cap", k.TEAL, "painted")
    trim = k.mat("trim", k.ORANGE, "painted")
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.STEEL_L, "metal")
    rubble = k.mat("rubble", k.CONCRETE_D, "rock", colour2=k.CONCRETE)

    # Stepped core: five columns stepping down from 3.5 m (left) to 1.2 m.
    # x spans -2.0 .. +2.0; faces recessed to 0.32 deep like wall-4m.
    cols = [
        ("col1", 1.2, -1.4, 3.5),
        ("col2", 0.8, -0.4, 2.6),
        ("col3", 0.9, 0.45, 2.0),
        ("col4", 0.7, 1.25, 1.5),
        ("col5", 0.4, 1.8, 1.2),
    ]
    for name, w, cx, h in cols:
        k.box(name, (w, 0.32, h), at=(cx, 0, h / 2), mat=wall, bevel=0.02)

    # Dark skirting band across the full width, full depth so it reads on
    # both sides, with a thin teal cap strip on top of it.
    k.box("skirt", (4.0, 0.4, 0.5), at=(0, 0, 0.25), mat=skirt, bevel=0.02)
    k.box("capstrip", (4.0, 0.4, 0.08), at=(0, 0, 0.54), mat=cap, bevel=0.01)

    # Orange trim band only on the intact top of the tall end.
    k.box("trim", (1.2, 0.4, 0.3), at=(-1.4, 0, 3.35), mat=trim, bevel=0.02)

    # Two steel pilasters on the tall columns, from cap strip up.
    for x, top in ((-1.4, 3.2), (-0.4, 2.6)):
        h = top - 0.58
        k.box(f"pilaster{x:+.1f}", (0.2, 0.36, h), at=(x, 0, 0.58 + h / 2),
              mat=steel, bevel=0.02)
    # Bolt heads on the front (+Y) face of each pilaster.
    for x, zs in ((-1.4, (1.2, 2.4)), (-0.4, (1.2, 2.0))):
        for z in zs:
            k.cyl(f"bolt{x:+.1f}_{z:.1f}", 0.035, 0.06, at=(x, 0.17, z),
                  rot=(90, 0, 0), mat=bolt, verts=12)

    # Jagged rubble lips on the two lowest steps, tilted boxes kept inside
    # the 0.4 m depth.
    k.box("jag1", (0.3, 0.26, 0.22), at=(1.6, 0.02, 1.55), rot=(0, 0, 22),
         mat=wall, bevel=0.01)
    k.box("jag2", (0.28, 0.26, 0.2), at=(0.92, -0.02, 1.95), rot=(0, 0, -18),
         mat=wall, bevel=0.01)

    # Loose chunks at the foot of the broken end, all inside y +-0.2.
    k.rock("chunk1", (0.44, 0.20, 0.28), at=(1.5, -0.01, 0.10), rot=(0, 0, 30),
           mat=rubble, seed=3, rough=0.25)
    k.rock("chunk2", (0.34, 0.16, 0.22), at=(1.72, 0.0, 0.09), rot=(0, 0, 20),
           mat=rubble, seed=7, rough=0.25)
    k.rock("chunk3", (0.3, 0.24, 0.18), at=(1.1, 0.0, 0.08), rot=(0, 0, 15),
           mat=rubble, seed=11, rough=0.25)
    k.box("chunk4", (0.3, 0.24, 0.2), at=(1.75, 0.0, 0.42), rot=(12, 0, 35),
         mat=wall, bevel=0.01)
