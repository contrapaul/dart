"""Shipping container: corrugated purple box along X, corner castings flush
with the outer faces, top/bottom side rails, double doors with two lock bars
and handle levers on the +X end, plain ribbed wall on the -X end.

Envelope: x +/-3.0, y +/-1.20, z 0..2.60 (6.0 x 2.4 x 2.6 m).
The core is 2.24 deep and 2.56 tall; the rails, castings and roof ribs
complete the 2.4 depth and 2.6 height."""


def build(k):
    body = k.mat("body", k.PURPLE, "painted", axis="X")
    trim = k.mat("trim", k.PURPLE_D, "painted", axis="X", wear=0.4)
    steel = k.mat("steel", k.STEEL, "metal", axis="Z")
    cast = k.mat("casting", k.STEEL_D, "painted", wear=0.5)

    # Core box: 6.0 x 2.24 x 2.56, bottom on z 0.
    core = k.box("core", (6.0, 2.24, 2.56), at=(0, 0, 1.28), mat=body, bevel=0.03)

    # Recesses on the +X end for the two door leaves (cutters run past the face).
    for sy in (-1, 1):
        k.cut(core, k.box(f"pocket{sy}", (0.12, 1.0, 2.40),
                          at=(3.0, sy * 0.51, 1.3), mat=body))

    # Eight corner castings, 0.18 m cubes flush with the outer faces
    # (outer faces on x +/-3.0 and y +/-1.20).
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in (0.09, 2.51):
                k.box(f"cast{sx}{sy}{z:.2f}", (0.18, 0.18, 0.18),
                      at=(sx * 2.91, sy * 1.11, z), mat=cast,
                      bevel=0.02, segments=1)

    # Top and bottom side rails on both long sides, full length.
    for sy in (-1, 1):
        for z in (0.06, 2.54):
            k.box(f"rail{sy}{z:.2f}", (6.0, 0.08, 0.12),
                  at=(0, sy * 1.16, z), mat=trim, bevel=0.02, segments=1)

    # Corrugation: vertical ribs on both long sides, 0.12 wide, 0.04 proud,
    # 2.4 m tall (side height minus 0.2), every 0.3 m along X.
    for sy in (-1, 1):
        for i in range(-9, 10):
            k.box(f"rib{sy}{i}", (0.12, 0.08, 2.4),
                  at=(i * 0.3, sy * 1.12, 1.3), mat=trim,
                  bevel=0.02, segments=1)

    # Five low ribs across the roof.
    for i in (-2.4, -1.2, 0.0, 1.2, 2.4):
        k.box(f"roof{i}", (0.12, 2.24, 0.04), at=(i, 0, 2.58),
              mat=trim, bevel=0.01, segments=1)

    # Door end (+X): two door leaves sitting in the recesses, faces 0.02
    # in from the end so the recess frame reads.
    for sy in (-1, 1):
        k.box(f"door{sy}", (0.06, 0.98, 2.36), at=(2.95, sy * 0.51, 1.3),
              mat=body, bevel=0.02, segments=1)

    # Two vertical lock bars per door, standing proud of the leaves with
    # their outer faces flush with x 3.0.
    for sy in (-1, 1):
        for yb in (0.27, 0.75):
            y = sy * yb
            k.cyl(f"bar{sy}{yb:.2f}", 0.03, 2.3, at=(2.97, y, 1.3),
                  mat=steel, verts=12, bevel=0.01, segments=1)
            # Handle lever on each bar, pointing away from the door centre.
            k.box(f"lever{sy}{yb:.2f}", (0.05, 0.24, 0.06),
                  at=(2.975, y + sy * 0.12, 1.1), mat=steel,
                  bevel=0.01, segments=1)

    # Hinges on the outer door edges.
    for sy in (-1, 1):
        for z in (0.65, 1.85):
            k.cyl(f"hinge{sy}{z:.2f}", 0.04, 0.26, at=(2.96, sy * 1.005, z),
                  mat=cast, verts=12)

    # Back end (-X): plain ribbed wall, five vertical strips flush with the end.
    for y in (-0.8, -0.4, 0.0, 0.4, 0.8):
        k.box(f"back{y}", (0.08, 0.12, 2.4), at=(-2.96, y, 1.3),
              mat=trim, bevel=0.02, segments=1)
