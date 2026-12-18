"""Wall 4 m with doorway: the modular factory wall with a centred 3.0 x 3.5 m
open doorway, framed in a thick orange trim. Same family as wall-4m: panelled
concrete core, darker skirting with a teal cap strip, orange top band, steel
pilasters with bolt heads. The doorway is clear from z 0 to z 3.5 over its
full 3 m width: the core, skirting and cap strip are separate pieces that
stop at the door frame, and nothing crosses the opening."""


def build(k):
    wall = k.mat("wall", k.CONCRETE, "panel", colour2=k.CONCRETE_D)
    skirt = k.mat("skirt", k.STEEL_D, "painted", wear=0.4)
    cap = k.mat("cap", k.TEAL, "painted")
    trim = k.mat("trim", k.ORANGE, "painted")
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.STEEL_L, "metal")

    # Core: side piers full height, and a top piece above the lintel.
    # All boxes stop outside the doorway airspace (x -1.5..1.5, z 0..3.5);
    # the frame's own posts and the lintel close the wall around the opening.
    for x in (-1.9, 1.9):
        k.box(f"core{x:+.1f}", (0.2, 0.32, 4.5), at=(x, 0, 2.25), mat=wall, bevel=0.02)
    k.box("core-top", (3.6, 0.32, 0.7), at=(0, 0, 4.15), mat=wall, bevel=0.02)

    # Skirting and teal cap strip: two segments each, stopping at the outer
    # faces of the door frame (x +-1.8) on both sides and both faces.
    for x in (-1.9, 1.9):
        k.box(f"skirt{x:+.1f}", (0.2, 0.4, 0.5), at=(x, 0, 0.25), mat=skirt, bevel=0.02)
        k.box(f"cap{x:+.1f}", (0.2, 0.4, 0.08), at=(x, 0, 0.54), mat=cap, bevel=0.01)

    # Orange trim band at the top, above the doorway.
    k.box("trim", (4.0, 0.4, 0.3), at=(0, 0, 4.35), mat=trim, bevel=0.02)

    # Thick trim frame around the doorway: jambs flush with the opening edge
    # (x +-1.5..1.8, floor to z 3.5), lintel across the top. Full 0.4 m deep,
    # flush with the bands, so the frame closes the wall around the opening.
    for s in (-1, 1):
        k.box(f"jamb{s:+d}", (0.3, 0.4, 3.5), at=(s * 1.65, 0, 1.75), mat=trim, bevel=0.02)
    k.box("lintel", (3.6, 0.4, 0.3), at=(0, 0, 3.65), mat=trim, bevel=0.02)

    # Two pilasters on the side piers, with bolt heads on the front (+Y).
    for x in (-1.9, 1.9):
        k.box(f"pilaster{x:+.1f}", (0.2, 0.36, 3.62), at=(x, 0, 2.39), mat=steel, bevel=0.02)
        for z in (1.2, 2.4, 3.6):
            k.cyl(f"bolt{x:+.1f}_{z:.1f}", 0.035, 0.06, at=(x, 0.17, z),
                  rot=(90, 0, 0), mat=bolt, verts=12)

    # Bolt heads on the trim frame: two per jamb, three across the lintel.
    for s in (-1, 1):
        for z in (0.9, 2.7):
            k.cyl(f"rivet{s:+d}_{z:.1f}", 0.03, 0.06, at=(s * 1.65, 0.17, z),
                  rot=(90, 0, 0), mat=bolt, verts=12)
    for x in (-1.2, 0.0, 1.2):
        k.cyl(f"rivet_{x:+.1f}", 0.03, 0.06, at=(x, 0.17, 3.65),
              rot=(90, 0, 0), mat=bolt, verts=12)
