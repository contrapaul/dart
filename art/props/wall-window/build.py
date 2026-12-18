"""Wall with window: the 4 m modular wall with an open 2 x 1.2 m window,
chunky frame and sill on BOTH faces (front +Y and back -Y).
Styled to match the approved wall-4m reference: panelled concrete core,
steel pilasters at both ends, dark steel skirting with a teal cap strip,
and an orange trim band at the top."""


def build(k):
    W, D, H = 4.0, 0.4, 4.5
    wall = k.mat("wall", k.CONCRETE, "panel", colour2=k.CONCRETE_D)
    skirt = k.mat("skirt", k.STEEL_D, "painted", wear=0.4)
    cap = k.mat("cap", k.TEAL, "painted")
    trim = k.mat("trim", k.ORANGE, "painted")
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.STEEL_L, "metal")
    frame = k.mat("frame", k.ORANGE, "plastic", wear=0.3)
    sill = k.mat("sill", k.CREAM, "plastic")

    # Core slab with the window cut through it. Opening 2.0 x 1.2 m,
    # bottom at 1.2 m: x -1..1, z 1.2..2.4. Overall depth stays 0.4 m
    # because the skirt and trim bands are full depth, as in wall-4m.
    core = k.box("core", (W, 0.32, H), at=(0, 0, H / 2), mat=wall, bevel=0.02)
    cutter = k.box("cut", (2.0, D + 0.2, 1.2), at=(0, 0, 1.8), mat=wall)
    k.cut(core, cutter)

    # Darker skirting band at the bottom, teal cap strip on top of it,
    # orange trim band at the top: same as wall-4m.
    k.box("skirt", (W, D, 0.5), at=(0, 0, 0.25), mat=skirt, bevel=0.02)
    k.box("capstrip", (W, D, 0.08), at=(0, 0, 0.54), mat=cap, bevel=0.01)
    k.box("trim", (W, D, 0.3), at=(0, 0, 4.35), mat=trim, bevel=0.02)

    # Steel pilasters at both ends only (none through the window),
    # from the cap strip up to the trim band, with bolt heads.
    for x in (-1.9, 1.9):
        k.box(f"pilaster{x:+.1f}", (0.2, 0.36, 3.62), at=(x, 0, 2.39),
              mat=steel, bevel=0.02)
        for z in (1.2, 2.4, 3.6):
            k.cyl(f"bolt{x:+.1f}_{z:.1f}", 0.035, 0.06, at=(x, 0.17, z),
                  rot=(90, 0, 0), mat=bolt, verts=12)

    # Chunky orange frame on both faces: bars 0.12 m wide, bevel 0.02,
    # standing 0.03 m proud of the recessed core face (y 0.16..0.19).
    for s in (1, -1):
        fy = s * (0.16 + 0.015)
        k.box(f"jambL{s}", (0.12, 0.03, 1.2), at=(-1.06, fy, 1.8), mat=frame, bevel=0.02)
        k.box(f"jambR{s}", (0.12, 0.03, 1.2), at=(1.06, fy, 1.8), mat=frame, bevel=0.02)
        k.box(f"head{s}", (2.24, 0.03, 0.12), at=(0, fy, 2.46), mat=frame, bevel=0.02)

    # Sill under the opening, full 0.4 m depth so the wall stays on the
    # catalogue size, spanning the whole opening.
    k.box("sill", (2.4, D, 0.1), at=(0, 0, 1.15), mat=sill, bevel=0.02)
