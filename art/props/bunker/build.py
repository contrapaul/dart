"""Bunker: low concrete bunker, sloped front and back, wide firing slit on the
front (+Y), steel door on the +X side. 6.0 x 5.0 x 2.5 m, standing on z 0."""


def build(k):
    conc = k.mat("conc", k.CONCRETE, "concrete")
    concd = k.mat("concd", k.CONCRETE_D, "concrete")
    steel = k.mat("steel", k.STEEL, "metal", wear=0.4)
    teal = k.mat("teal", k.TEAL, "painted", wear=0.3)

    # Body: sides vertical at x = +/-3.0, front and back slope inward with height.
    # Profile seen from +Y, extruded 6.0 m along X after the Z rotation.
    body = k.prism("body", [(-2.5, 0), (2.5, 0), (1.9, 2.2), (-1.9, 2.2)],
                   6.0, at=(0, 0, 0), rot=(0, 0, 90), mat=conc, bevel=0.04)

    # Dark skirting band around the base (cut later for the door).
    skirt = k.box("skirt", (6.1, 5.1, 0.4), at=(0, 0, 0.2), mat=concd, bevel=0.03)

    # Roof: slab with a steel trim band, then a smaller dark cap. Top at z 2.5.
    k.box("roof1", (6.0, 5.0, 0.18), at=(0, 0, 2.29), mat=conc, bevel=0.03)
    k.box("rooftrim", (6.1, 5.1, 0.07), at=(0, 0, 2.235), mat=steel, bevel=0.015)
    k.box("roof2", (5.4, 4.4, 0.12), at=(0, 0, 2.44), mat=concd, bevel=0.02)

    # Wide firing slit: recess cut into the sloped front face.
    k.cut(body, k.box("slitcut", (3.8, 1.3, 0.42), at=(0, 2.35, 1.3), mat=conc))
    # Door opening on the +X side, clear down to the floor (cuts body and skirt).
    k.cut(body, k.box("doorcut", (1.2, 1.2, 2.05), at=(2.95, 0, 0.925), mat=conc))
    k.cut(skirt, k.box("doorcut2", (1.2, 1.2, 2.05), at=(2.95, 0, 0.925), mat=concd))

    # Slit dressing: dark inset, steel hood above, steel sill below, two bolts.
    k.box("slitin", (3.7, 0.06, 0.38), at=(0, 1.73, 1.3), mat=steel)
    k.box("hood", (4.1, 0.55, 0.1), at=(0, 2.12, 1.63), mat=steel, bevel=0.02)
    k.box("sill", (4.1, 0.35, 0.08), at=(0, 2.16, 1.03), mat=steel, bevel=0.015)
    for s in (-1, 1):
        k.cyl(f"bolt{s}", 0.05, 0.08, at=(s * 1.75, 2.4, 1.63), rot=(90, 0, 0),
              mat=steel, verts=12)

    # Door: teal panel set back in the opening, steel frame, handle and hinges.
    k.box("doorpanel", (0.16, 1.0, 1.85), at=(2.84, 0, 0.945), mat=teal, bevel=0.02)
    for s in (-1, 1):
        k.box(f"jamb{s}", (0.16, 0.12, 1.95), at=(2.92, s * 0.54, 0.975),
              mat=steel, bevel=0.015)
    k.box("header", (0.16, 1.32, 0.14), at=(2.92, 0, 2.02), mat=steel, bevel=0.015)
    k.box("handle", (0.08, 0.07, 0.24), at=(2.72, 0.35, 1.05), mat=steel, bevel=0.01)
    for z in (0.55, 1.45):
        k.box(f"hinge{z}", (0.1, 0.1, 0.18), at=(2.78, -0.53, z), mat=steel)

    # Back: vent box and panel, tilted to sit flush on the slope (about 15 deg).
    k.box("vent", (0.7, 0.35, 0.55), at=(-1.5, -2.2, 1.5), rot=(-15, 0, 0),
         mat=steel, bevel=0.02)
    k.box("ventface", (0.56, 0.1, 0.4), at=(-1.5, -2.36, 1.5), rot=(-15, 0, 0),
         mat=concd, bevel=0.01)
    k.box("backpanel", (1.3, 0.14, 1.1), at=(1.3, -2.16, 1.15), rot=(-15, 0, 0),
         mat=concd, bevel=0.02)

    # Left side (-X): a dark panel so this side is not blank either.
    k.box("sidepanel", (0.1, 0.9, 0.7), at=(-3.02, 0.6, 1.2), mat=concd, bevel=0.015)

    # Steel pilasters on the four vertical corners of the sides.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"pil{sx}{sy}", (0.1, 0.3, 2.1), at=(sx * 3.02, sy * 1.7, 1.1),
                  mat=steel, bevel=0.02)
