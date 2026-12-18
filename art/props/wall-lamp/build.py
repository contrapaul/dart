"""Wall lamp: a caged bulkhead lamp on a wall plate. The plate is the back at -Y,
the body and glowing glass face the front (+Y). Street family: teal painted metal,
dark teal cage, orange cap, warm cream glow."""


def build(k):
    plate = k.mat("plate", k.TEAL_D, "painted", wear=0.4)
    body = k.mat("body", k.TEAL, "painted")
    cage = k.mat("cage", k.TEAL_D, "painted")
    cap = k.mat("cap", k.ORANGE, "painted")
    bolt = k.mat("bolt", k.STEEL, "metal")
    glass = k.mat("glass", k.CORE, "glow", glow=3)

    # Wall plate: the back, flat against the wall at -Y. z 0 to 0.46.
    k.box("plate", (0.40, 0.04, 0.46), at=(0, -0.18, 0.23), mat=plate, bevel=0.015)
    # Four bolts on the plate face.
    for sx in (-1, 1):
        for z in (0.07, 0.39):
            k.cyl(f"bolt{sx}{z:.2f}", 0.02, 0.03, at=(sx * 0.135, -0.155, z),
                  rot=(90, 0, 0), mat=bolt, verts=12)

    # Body: a stub from the plate, then a collar the glass hangs in.
    k.cyl("arm", 0.05, 0.10, at=(0, -0.13, 0.25), rot=(90, 0, 0), mat=body, verts=12)
    k.cyl("collar", 0.075, 0.08, at=(0, -0.06, 0.25), rot=(90, 0, 0), mat=cage, verts=12, bevel=0.01)

    # The glowing glass ball, warm cream.
    k.sphere("glass", 0.12, at=(0, 0.035, 0.25), mat=glass, segments=8)

    # The cage: three rings around the glass and four vertical bars.
    k.torus("ring_mid", 0.145, 0.02, at=(0, 0.035, 0.25), mat=cage, major=16, minor=6)
    k.torus("ring_top", 0.145, 0.02, at=(0, 0.035, 0.37), mat=cage, major=16, minor=6)
    k.torus("ring_bot", 0.145, 0.02, at=(0, 0.035, 0.13), mat=cage, major=16, minor=6)
    d = 0.145 * 0.7071  # bars at the corners, on the rings
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"bar{sx}{sy}", 0.02, 0.24, at=(sx * d, 0.035 + sy * d, 0.25),
                  mat=cage, verts=12)

    # Orange hood cap over the cage, with a small finial on top.
    k.cyl("cap", 0.16, 0.08, at=(0, 0.035, 0.41), mat=cap, r2=0.05, verts=16, bevel=0.01)
    k.sphere("finial", 0.03, at=(0, 0.035, 0.465), mat=cage, segments=6)