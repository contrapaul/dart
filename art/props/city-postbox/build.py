"""Postbox: a chunky round red pillar box on a concrete base, domed cap,
front slot plate and a small cream plate. No letters or symbols."""


def build(k):
    red = k.mat("red", k.RED, "painted")
    red_d = k.mat("red_d", k.RED_D, "painted")
    ink = k.mat("ink", k.INK, "plastic")
    cream = k.mat("cream", k.CREAM, "plastic")
    base = k.mat("base", k.CONCRETE, "concrete")

    # Base: square concrete slab, bottom at z 0.
    k.box("base", (0.54, 0.54, 0.12), at=(0, 0, 0.06), mat=base, bevel=0.02)

    # Body: a round pillar, z 0.12 to 1.15, gently tapered.
    body_profile = [
        (0.0, 0.0), (0.26, 0.0), (0.26, 0.08), (0.24, 0.14),
        (0.235, 0.85), (0.24, 0.92), (0.24, 1.03), (0.0, 1.03),
    ]
    k.lathe("body", body_profile, at=(0, 0, 0.12), mat=red, verts=16)

    # Collar rings, one low and one under the cap.
    k.cyl("collar_low", 0.25, 0.05, at=(0, 0, 0.38), mat=red_d, verts=16, bevel=0.01)
    k.cyl("collar_top", 0.255, 0.06, at=(0, 0, 1.13), mat=red_d, verts=16, bevel=0.01)

    # Cap: a dark ring then a red dome, top of the dome at z 1.40.
    k.cyl("cap_ring", 0.275, 0.10, at=(0, 0, 1.17), mat=red_d, verts=16, bevel=0.015)
    dome_profile = [
        (0.0, 0.0), (0.25, 0.0), (0.25, 0.04), (0.20, 0.12),
        (0.10, 0.18), (0.0, 0.20),
    ]
    k.lathe("dome", dome_profile, at=(0, 0, 1.20), mat=red, verts=16)

    # Front slot on +Y: a cream frame plate with a dark slot across it.
    k.box("slot_plate", (0.22, 0.05, 0.16), at=(0, 0.235, 0.95), mat=cream, bevel=0.01)
    k.box("slot", (0.16, 0.06, 0.035), at=(0, 0.24, 0.95), mat=ink, bevel=0.008)

    # A small cream information plate on the front, lower down.
    k.box("info_plate", (0.15, 0.04, 0.22), at=(0, 0.235, 0.55), mat=cream, bevel=0.012)

    # Four anchor bolts on the base, one near each corner.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"bolt{sx}{sy}", 0.022, 0.045, at=(sx * 0.21, sy * 0.21, 0.135),
                  mat=ink, verts=10)

    # Back: a dark access panel with two hinge straps, so the back is not blank.
    k.box("back_panel", (0.20, 0.05, 0.55), at=(0, -0.225, 0.65), mat=red_d, bevel=0.01)
    for i, z in enumerate((0.45, 0.85)):
        k.box(f"hinge{i}", (0.05, 0.035, 0.10), at=(-0.115, -0.245, z), mat=ink, bevel=0.008)
