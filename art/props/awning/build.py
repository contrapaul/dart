"""Awning: a striped fabric shop awning (orange and cream), sloping down
toward the front (+Y). Hangs on a wall at ~3 m.

Family: walls and structure: teal painted frame, steel hardware, orange trim.
Slope: fabric surface runs from (y -0.73, z 0.90) down to (y 0.69, z 0.40),
so the pitch angle is atan(0.50 / 1.41) = 19.6 degrees.

Round 2 (REVIEW): wall rail at the back edge, two pipe support arms with
foot plates, and a scalloped valance of six half discs under the front
strip. Total height ~1.0 m, bottom of the valance discs on z 0.
"""


def build(k):
    fab_o = k.mat("fab-o", k.ORANGE, "fabric")
    fab_c = k.mat("fab-c", k.CREAM, "fabric")
    frame = k.mat("frame", k.TEAL, "painted", wear=0.3)
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)

    a = 19.6  # slope angle, degrees; front (+Y) end is lower

    # Roll housing along the wall at the top back (z 0.86..1.00, y -0.75..-0.59).
    k.box("housing", (3.0, 0.16, 0.14), at=(0, -0.67, 0.93), mat=frame, bevel=0.02)

    # Wall rail along the back edge, under the housing (z 0.81..0.93).
    k.box("rail", (3.0, 0.10, 0.12), at=(0, -0.70, 0.87), mat=frame, bevel=0.02)

    # Eight fabric stripes, alternating orange and cream, total width 2.88.
    # Back edge buried in the rail, front edge buried in the front strip.
    for i in range(8):
        x = -1.26 + i * 0.36
        k.box(f"stripe{i}", (0.36, 1.50, 0.035), at=(x, -0.02, 0.65),
              rot=(-a, 0, 0), mat=(fab_o if i % 2 == 0 else fab_c), bevel=0.01)

    # Teal edge bands binding the two sloping sides of the fabric.
    for s in (-1, 1):
        k.box(f"edge{s}", (0.06, 1.50, 0.04), at=(s * 1.47, -0.02, 0.65),
              rot=(-a, 0, 0), mat=frame, bevel=0.01)

    # Front strip, 0.15 m tall (z 0.25..0.40): hides the top of the valance
    # discs; the fabric front edge is buried in it.
    k.box("frontstrip", (3.0, 0.06, 0.15), at=(0, 0.70, 0.325), mat=frame, bevel=0.01)

    # Front bar above the strip (z 0.38..0.52): caps the fabric edge and
    # hides the rest of the discs' top halves.
    k.box("frontbar", (3.0, 0.08, 0.14), at=(0, 0.70, 0.45), mat=frame, bevel=0.02)

    # Scalloped valance: six half discs r 0.25, facing +Y, centres on the
    # strip's bottom edge (z 0.25) so they hang below the front edge and
    # their bottoms touch z 0. Alternating orange and cream.
    for i in range(6):
        x = -1.25 + i * 0.5
        k.cyl(f"valance{i}", 0.25, 0.02, at=(x, 0.69, 0.25), rot=(90, 0, 0),
              mat=(fab_o if i % 2 == 0 else fab_c), verts=24)

    # Two support arms: from the rail down the wall to 0.5 m below the
    # canopy's back edge (z 0.40), then out to the front corner, buried in
    # the front strip. Teal painted pipe.
    for s in (-1, 1):
        k.pipe(f"arm{s}", [(s * 1.4, -0.71, 0.87), (s * 1.4, -0.71, 0.40),
                           (s * 1.4, 0.69, 0.32)], 0.03, mat=frame, verts=12)
        # Small round foot plate where each arm meets the wall.
        k.cyl(f"foot{s}", 0.07, 0.02, at=(s * 1.4, -0.74, 0.40), rot=(90, 0, 0),
              mat=steel, verts=12)

    # Bolt heads on the front face of the housing.
    for x in (-1.2, -0.4, 0.4, 1.2):
        k.cyl(f"bolt{x:+.1f}", 0.03, 0.05, at=(x, -0.565, 0.93),
              rot=(90, 0, 0), mat=steel, verts=12)
