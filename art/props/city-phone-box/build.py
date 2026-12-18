"""Phone booth: a slim green framed glass box with a rounded roof cap,
a door with a handle on the front (+Y), and a phone and shelf inside."""


def build(k):
    frame = k.mat("frame", k.ROOF_GREEN, "painted")
    trim = k.mat("trim", "#2e7d54", "painted")
    glass = k.mat("glass", k.SKY, "plastic", rough=0.1)
    cream = k.mat("cream", k.CREAM, "plastic")
    base = k.mat("base", k.CONCRETE, "concrete")

    # Plinth and four corner posts, z 0.12 to 2.10.
    k.box("plinth", (1.1, 1.1, 0.12), at=(0, 0, 0.06), mat=base, bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"post{sx}{sy}", (0.09, 0.09, 1.98),
                  at=(sx * 0.505, sy * 0.505, 1.11), mat=frame, bevel=0.015)
    # Top rails between the posts, z 2.04 to 2.22.
    for s in (-1, 1):
        k.box(f"railx{s}", (1.01, 0.09, 0.18), at=(0, s * 0.505, 2.13), mat=frame, bevel=0.015)
        k.box(f"raily{s}", (0.09, 1.01, 0.18), at=(s * 0.505, 0, 2.13), mat=frame, bevel=0.015)
    # Glass on the back and two sides.
    k.box("glass_back", (0.98, 0.04, 1.92), at=(0, -0.505, 1.08), mat=glass)
    for s in (-1, 1):
        k.box(f"glass_side{s}", (0.04, 0.98, 1.92), at=(s * 0.505, 0, 1.08), mat=glass)
    # Door on the front (+Y): two stiles, two rails, glass insert.
    for s in (-1, 1):
        k.box(f"door_stile{s}", (0.07, 0.06, 1.92), at=(s * 0.395, 0.505, 1.08), mat=frame, bevel=0.01)
    k.box("door_rail_lo", (0.72, 0.06, 0.09), at=(0, 0.505, 0.165), mat=frame, bevel=0.01)
    k.box("door_rail_hi", (0.72, 0.06, 0.09), at=(0, 0.505, 1.995), mat=frame, bevel=0.01)
    k.box("door_mid", (0.72, 0.06, 0.06), at=(0, 0.505, 1.08), mat=frame, bevel=0.01)
    # No glass in the door: the open frame shows the phone inside.
    # Roof cap and rounded crown, top at z 2.4.
    k.box("cap", (1.1, 1.1, 0.14), at=(0, 0, 2.25), mat=trim, bevel=0.04)
    k.sphere("crown", 0.5, at=(0, 0, 2.28), mat=trim, scale=(1, 1, 0.24), segments=12)
    # Mid rails across the fixed glass at eye height.
    k.box("mid_back", (0.98, 0.05, 0.06), at=(0, -0.505, 1.08), mat=frame, bevel=0.01)
    for s in (-1, 1):
        k.box(f"mid_side{s}", (0.05, 0.98, 0.06), at=(s * 0.505, 0, 1.08), mat=frame, bevel=0.01)
    # Cream band at waist height round the outside of the three fixed sides.
    k.box("band_back", (1.1, 0.05, 0.14), at=(0, -0.53, 1.0), mat=cream, bevel=0.01)
    for s in (-1, 1):
        k.box(f"band_side{s}", (0.05, 1.1, 0.14), at=(s * 0.53, 0, 1.0), mat=cream, bevel=0.01)
    # Glowing panel in the ceiling so the inside is lit.
    lamp = k.mat("lamp", k.CREAM, "plastic", glow=1.5)
    k.box("ceiling_lamp", (0.7, 0.7, 0.04), at=(0, 0, 2.16), mat=lamp)
    # Door handle and hinges on the front.
    steel = k.mat("steel", k.STEEL, "metal")
    k.cyl("handle", 0.02, 0.28, at=(0.30, 0.53, 1.10), mat=steel, verts=12)
    for z in (0.55, 1.60):
        k.cyl(f"hinge{z:.2f}", 0.025, 0.10, at=(-0.42, 0.52, z), mat=steel, verts=12)
    # Inside, on the back wall facing the door: phone at chest height,
    # a shelf under it with a thick book, and a coin box below.
    charcoal = k.mat("charcoal", k.CHARCOAL, "plastic")
    k.box("shelf", (0.80, 0.28, 0.04), at=(0, -0.33, 1.00), mat=steel, bevel=0.01)
    k.box("book", (0.16, 0.22, 0.06), at=(-0.22, -0.33, 1.05), mat=cream, bevel=0.01)
    k.box("phone_body", (0.25, 0.15, 0.35), at=(0, -0.41, 1.35), mat=frame, bevel=0.02)
    k.box("handset", (0.06, 0.07, 0.30), at=(0.16, -0.40, 1.35), mat=charcoal, bevel=0.015)
    k.box("keypad", (0.12, 0.02, 0.12), at=(0, -0.325, 1.28), mat=steel, bevel=0.005)
    k.box("coin_box", (0.22, 0.10, 0.16), at=(0, -0.43, 0.72), mat=trim, bevel=0.01)