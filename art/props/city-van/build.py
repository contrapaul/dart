"""Delivery van: a boxy 1990s cab-over van. Cab at the front (+Y), tall box
body behind with a sliding side door and rear doors, round headlights,
orange and cream bands round the box."""


def build(k):
    body = k.mat("body", k.TEAL, "painted", wear=0.25)
    steel = k.mat("steel", k.STEEL_D, "painted", wear=0.3)
    tyre = k.mat("tyre", k.INK, "rubber")
    orange = k.mat("band_o", k.ORANGE, "plastic")
    cream = k.mat("band_c", k.CREAM, "plastic")
    glass = k.mat("glass", k.GLASS, "plastic", rough=0.15)
    lamp = k.mat("lamp", k.CORE, "glow", glow=2)

    # Chassis rail tying cab and box together, low between the wheels.
    k.box("chassis", (1.7, 4.3, 0.26), at=(0, 0, 0.42), mat=steel, bevel=0.02)
    # The tall box body: y -2.3 to +0.8, z 0.5 to 2.2.
    k.box("box_body", (1.9, 3.1, 1.7), at=(0, -0.75, 1.35), mat=body, bevel=0.03)
    # The cab: y +0.8 to +2.3, z 0.5 to 1.7.
    k.box("cab", (1.9, 1.5, 1.2), at=(0, 1.55, 1.1), mat=body, bevel=0.06)
    # Bumpers front and back.
    k.box("bumper_f", (1.98, 0.22, 0.24), at=(0, 2.25, 0.42), mat=steel, bevel=0.03)
    k.box("bumper_r", (1.98, 0.22, 0.24), at=(0, -2.25, 0.42), mat=steel, bevel=0.03)
    # Colour bands round the box: orange over cream, a little proud of the walls.
    k.box("band_orange", (1.96, 3.12, 0.26), at=(0, -0.75, 1.62), mat=orange, bevel=0.01)
    k.box("band_cream", (1.96, 3.12, 0.14), at=(0, -0.75, 1.38), mat=cream, bevel=0.01)
    # Flat roof panel and a small vent for interest from above.
    k.box("roof_panel", (1.5, 2.6, 0.05), at=(0, -0.75, 2.19), mat=cream, bevel=0.01)
    k.box("roof_vent", (0.45, 0.4, 0.06), at=(0, -1.5, 2.22), mat=steel, bevel=0.01)
    # Windshield and side windows, slightly proud of the cab walls.
    k.box("windshield", (1.5, 0.1, 0.52), at=(0, 2.26, 1.32), mat=glass, bevel=0.01)
    k.box("visor", (1.56, 0.14, 0.08), at=(0, 2.25, 1.63), mat=cream, bevel=0.01)
    for sx in (-1, 1):
        k.box(f"side_window{sx}", (0.09, 0.8, 0.5), at=(sx * 0.93, 1.5, 1.32),
              mat=glass, bevel=0.01)
    # Round headlights and a small grille between them.
    for sx in (-1, 1):
        k.cyl(f"headlight{sx}", 0.14, 0.1, at=(sx * 0.6, 2.29, 0.82),
              rot=(90, 0, 0), mat=lamp, verts=16)
    k.box("grille", (0.75, 0.07, 0.18), at=(0, 2.3, 0.75), mat=steel, bevel=0.01)
    # Rear doors: two panels, a steel handle and a hinge on each.
    for sx in (-1, 1):
        k.box(f"rear_door{sx}", (0.88, 0.06, 1.5), at=(sx * 0.455, -2.31, 1.3),
              mat=body, bevel=0.01)
        k.box(f"rear_handle{sx}", (0.06, 0.05, 0.4), at=(sx * 0.12, -2.36, 1.3),
              mat=steel, bevel=0.01)
        k.box(f"rear_hinge{sx}", (0.07, 0.05, 0.14), at=(sx * 0.86, -2.35, 1.85),
              mat=steel, bevel=0.01)
    # Sliding door on the +X side of the box: a cream panel on its rail,
    # with a handle. It sits just inside the bands.
    k.box("slide_rail", (0.05, 2.9, 0.08), at=(0.96, -0.75, 1.98), mat=steel, bevel=0.01)
    k.box("slide_door", (0.05, 1.15, 1.3), at=(0.95, -0.6, 1.22), mat=cream, bevel=0.01)
    k.box("slide_handle", (0.06, 0.24, 0.07), at=(0.98, -0.15, 1.2), mat=steel, bevel=0.01)
    # Mirror heads on short arms at the cab's front corners.
    for sx in (-1, 1):
        k.box(f"mirror{sx}", (0.08, 0.16, 0.22), at=(sx * 0.98, 2.0, 1.42),
              mat=steel, bevel=0.01)
    # Hubcaps proud of each wheel.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"hubcap{sx}{sy}", 0.16, 0.27, at=(sx * 0.82, sy * 1.5, 0.33),
                  rot=(0, 90, 0), mat=cream, verts=16)
    # Four wheels: front axle under the cab, rear axle under the box.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"wheel{sx}{sy}", 0.33, 0.24, at=(sx * 0.82, sy * 1.5, 0.33),
                  rot=(0, 90, 0), mat=tyre, verts=16)
