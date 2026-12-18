"""Conveyor belt section along X: rubber belt on rollers, steel frame on
legs, orange side guards, teal motor at the -X end. 4.0 x 1.2 x 1.0 m."""


def build(k):
    belt = k.mat("belt", k.CHARCOAL, "rubber")
    frame = k.mat("frame", k.STEEL_D, "painted", wear=0.4)
    guard = k.mat("guard", k.ORANGE, "panel", colour2=k.ORANGE_D)
    motor = k.mat("motor", k.TEAL, "painted", wear=0.3)

    # Belt: sits between the side rails, top at 0.90.
    k.box("belt", (3.70, 0.90, 0.06), at=(0, 0, 0.87), mat=belt, bevel=0.01)
    # Rollers under the belt: two big end rollers, four support rollers.
    for s in (-1, 1):
        k.cyl(f"roller_end{s}", 0.10, 0.90, at=(s * 1.78, 0, 0.74),
              rot=(90, 0, 0), mat=frame, verts=16, bevel=0.01)
    for x in (-1.12, -0.40, 0.40, 1.12):
        k.cyl(f"roller_{x}", 0.05, 0.90, at=(x, 0, 0.81),
              rot=(90, 0, 0), mat=frame, verts=16, bevel=0.01)
    # Side rails, full length, top at 0.97.
    for s in (-1, 1):
        k.box(f"rail{s}", (4.00, 0.10, 0.30), at=(0, s * 0.50, 0.82),
             mat=frame, bevel=0.02)
    # Orange side guards over the belt edges, top at 1.00.
    for s in (-1, 1):
        k.box(f"guard{s}", (3.80, 0.10, 0.16), at=(0, s * 0.55, 0.92),
             mat=guard, bevel=0.02)
        # Steel end caps flush with the rail ends.
        for e in (-1, 1):
            k.box(f"cap{s}{e}", (0.10, 0.10, 0.16), at=(e * 1.95, s * 0.55, 0.92),
                 mat=frame, bevel=0.02)
    # Legs and feet.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"foot{sx}{sy}", (0.26, 0.26, 0.05), at=(sx * 1.70, sy * 0.45, 0.025),
                 mat=frame, bevel=0.02)
            k.box(f"leg{sx}{sy}", (0.14, 0.14, 0.65), at=(sx * 1.70, sy * 0.45, 0.375),
                 mat=frame, bevel=0.02)
    # Braces: two long ones along X, two short ones across Y at the ends.
    for s in (-1, 1):
        k.box(f"brace_x{s}", (3.30, 0.08, 0.08), at=(0, s * 0.45, 0.30),
             mat=frame, bevel=0.01)
        k.box(f"brace_y{s}", (0.08, 0.80, 0.08), at=(s * 1.70, 0, 0.30),
             mat=frame, bevel=0.01)
    # Teal motor on the +Y side of the frame at the -X end, with vent slats.
    k.box("motor", (0.34, 0.24, 0.24), at=(-1.80, 0.45, 0.72), mat=motor, bevel=0.02)
    for i, z in enumerate((0.66, 0.72, 0.78)):
        k.box(f"vent{i}", (0.26, 0.02, 0.025), at=(-1.80, 0.58, z), mat=frame, bevel=0)
