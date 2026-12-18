"""Rooftop water tank: a teal round tank on a steel stand with cross braces,
a concrete base plate, a ladder up the back, and a pipe down to the base."""


def build(k):
    base = k.mat("base", k.CONCRETE, "concrete")
    steel = k.mat("steel", k.STEEL, "metal")
    tank = k.mat("tank", k.TEAL, "painted", wear=0.3)
    accent = k.mat("accent", k.ORANGE, "painted")

    # Base plate, bottom at z 0.
    k.box("base_plate", (2.2, 2.2, 0.15), at=(0, 0, 0.075), mat=base, bevel=0.03)

    # Four legs, z 0.15 to 2.45.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"leg{sx}{sy}", 0.07, 2.3, at=(sx * 0.8, sy * 0.8, 1.3),
                  mat=steel, verts=12)

    # Ring beams under the tank.
    for s in (-1, 1):
        k.box(f"ringx{s}", (1.74, 0.1, 0.1), at=(0, s * 0.8, 2.5), mat=steel, bevel=0.015)
        k.box(f"ringy{s}", (0.1, 1.74, 0.1), at=(s * 0.8, 0, 2.5), mat=steel, bevel=0.015)

    # Cross braces: two diagonals per side, X pattern.
    br_l = 2.79
    for s in (-1, 1):
        k.box(f"brx{s}", (0.07, 0.07, br_l), at=(0, s * 0.8, 1.3),
              rot=(0, 35, 0), mat=steel, bevel=0.01)
        k.box(f"brx2{s}", (0.07, 0.07, br_l), at=(0, s * 0.8, 1.3),
              rot=(0, -35, 0), mat=steel, bevel=0.01)
        k.box(f"bry{s}", (0.07, 0.07, br_l), at=(s * 0.8, 0, 1.3),
              rot=(35, 0, 0), mat=steel, bevel=0.01)
        k.box(f"bry2{s}", (0.07, 0.07, br_l), at=(s * 0.8, 0, 1.3),
              rot=(-35, 0, 0), mat=steel, bevel=0.01)

    # Tank body: lathe, r 1.0, z 2.45 to 3.95 with a domed top.
    profile = [
        (0.0, 0.0), (0.9, 0.0), (1.0, 0.12), (1.0, 1.3), (0.88, 1.45),
        (0.55, 1.5), (0.0, 1.5),
    ]
    k.lathe("tank_body", profile, at=(0, 0, 2.45), mat=tank, verts=24)

    # Band rings around the tank.
    k.torus("band_low", 1.01, 0.045, at=(0, 0, 2.75), mat=accent, major=24, minor=8)
    k.torus("band_high", 1.01, 0.045, at=(0, 0, 3.45), mat=accent, major=24, minor=8)

    # Manhole cap on top.
    k.cyl("cap", 0.22, 0.1, at=(0, 0, 3.95), mat=accent, verts=16, bevel=0.02)

    # Ladder up the back (-Y).
    for s in (-1, 1):
        k.cyl(f"rail{s}", 0.045, 3.9, at=(s * 0.22, -1.05, 1.95), mat=steel, verts=10)
    for i in range(10):
        k.cyl(f"rung{i}", 0.03, 0.44, at=(0, -1.05, 0.35 + i * 0.35),
              rot=(0, 90, 0), mat=steel, verts=8)

    # Pipe from the tank down to the base plate.
    k.pipe("pipe", [(0.7, 0.75, 2.55), (0.95, 0.95, 2.3), (0.95, 0.95, 0.4),
                    (0.8, 0.8, 0.25)], 0.06, mat=steel)
    # Valve wheel on the pipe near the bottom.
    k.torus("valve", 0.12, 0.03, at=(0.95, 0.78, 0.7), rot=(90, 0, 0), mat=accent,
            major=16, minor=8)