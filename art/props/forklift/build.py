"""Forklift: a chunky toy forklift. Teal body, orange cage roof and forks,
dark chassis and mast, big rubber wheels, front details on +Y."""


def build(k):
    body = k.mat("body", k.TEAL, "painted", wear=0.25)
    trim = k.mat("trim", k.ORANGE, "plastic")
    dark = k.mat("dark", k.STEEL_D, "painted")
    metal = k.mat("metal", k.STEEL, "metal")
    tyre = k.mat("tyre", k.CHARCOAL, "rubber")
    lamp = k.mat("lamp", k.CREAM, "plastic", glow=3)
    rear = k.mat("rear", k.RED, "plastic")

    # Chassis and cab floor.
    k.box("chassis", (1.0, 2.3, 0.24), at=(0, -0.20, 0.32), mat=dark, bevel=0.02)
    k.box("floor", (1.0, 1.4, 0.12), at=(0, -0.25, 0.50), mat=dark, bevel=0.02)

    # Engine body at the back, with an orange band near the top.
    k.box("body", (0.95, 0.70, 0.75), at=(0, -1.05, 0.815), mat=body, bevel=0.03)
    k.box("band", (0.99, 0.74, 0.12), at=(0, -1.05, 1.10), mat=trim, bevel=0.02)

    # Rear lights on the back face.
    for s in (-1, 1):
        k.box(f"rearlight{s}", (0.12, 0.05, 0.10), at=(s * 0.35, -1.415, 0.95), mat=rear, bevel=0.01)

    # Cab cage: four posts and an orange roof.
    for sx in (-1, 1):
        for sy in (-0.85, 0.35):
            k.box(f"post{sx}{sy}", (0.10, 0.10, 1.85), at=(sx * 0.48, sy, 1.425), mat=dark, bevel=0.015)
    k.box("roof", (1.15, 1.55, 0.12), at=(0, -0.25, 2.34), mat=trim, bevel=0.03)
    # Two headlights set into the front edge of the roof.
    for s in (-1, 1):
        k.cyl(f"headlight{s}", 0.06, 0.05, at=(s * 0.35, 0.53, 2.34), rot=(90, 0, 0), mat=lamp, verts=12)

    # Seat and steering.
    k.box("seat", (0.55, 0.45, 0.16), at=(0, -0.45, 0.64), mat=dark, bevel=0.02)
    k.box("seatback", (0.55, 0.13, 0.50), at=(0, -0.62, 0.95), mat=dark, bevel=0.02)
    k.cyl("column", 0.045, 0.55, at=(0, 0.05, 0.83), rot=(20, 0, 0), mat=metal, verts=12)
    k.torus("wheel", 0.15, 0.03, at=(0, -0.05, 1.09), rot=(20, 0, 0), mat=dark)

    # Dash with a glowing lamp and two orange knobs.
    k.box("dash", (0.55, 0.20, 0.28), at=(0, 0.22, 0.70), mat=metal, bevel=0.02)
    k.cyl("dashlamp", 0.05, 0.04, at=(0.15, 0.33, 0.80), rot=(90, 0, 0), mat=lamp, verts=12)
    for i, x in enumerate((-0.05, -0.18)):
        k.cyl(f"knob{i}", 0.035, 0.04, at=(x, 0.33, 0.68), rot=(90, 0, 0), mat=trim, verts=12)

    # Mast: two rails, two cross braces, hydraulic cylinder and rod.
    for s in (-1, 1):
        k.box(f"rail{s}", (0.12, 0.18, 1.90), at=(s * 0.35, 0.60, 1.15), mat=dark, bevel=0.015)
    for i, z in enumerate((0.65, 1.75)):
        k.box(f"brace{i}", (0.82, 0.12, 0.14), at=(0, 0.60, z), mat=dark, bevel=0.01)
    k.cyl("hydra", 0.07, 1.00, at=(0, 0.62, 0.85), mat=metal, verts=12)
    k.cyl("rod", 0.035, 0.90, at=(0, 0.62, 1.55), mat=metal, verts=12)

    # Carriage and the two forks, pointing +Y.
    k.box("carriage", (0.95, 0.10, 0.55), at=(0, 0.74, 0.55), mat=metal, bevel=0.02)
    for s in (-1, 1):
        k.box(f"forkup{s}", (0.14, 0.07, 0.55), at=(s * 0.32, 0.825, 0.55), mat=trim, bevel=0.01)
        k.box(f"forkblade{s}", (0.14, 0.58, 0.07), at=(s * 0.32, 1.08, 0.30), mat=trim, bevel=0.01)

    # Big wheels with steel hubs.
    for sx in (-1, 1):
        for sy in (0.95, -0.95):
            k.cyl(f"wheel{sx}{sy}", 0.32, 0.24, at=(sx * 0.54, sy, 0.32), rot=(0, 90, 0), mat=tyre, verts=16, bevel=0.02)
            k.cyl(f"hub{sx}{sy}", 0.13, 0.05, at=(sx * 0.675, sy, 0.32), rot=(0, 90, 0), mat=metal, verts=12, bevel=0.01)
