"""Pavement guardrail: three chunky posts on concrete feet, two rounded
cream rails with teal tips. Modular 4 m long, 1 m high."""


def build(k):
    cream = k.mat("cream", k.CREAM, "painted", wear=0.3)
    teal = k.mat("teal", k.TEAL, "painted")
    base = k.mat("base", k.CONCRETE, "concrete")

    RAIL_R = 0.08          # rail radius
    RAIL_TOP = 0.82        # upper rail centre height
    RAIL_LOW = 0.50        # lower rail centre height
    POST_R = 0.11
    POST_X = 1.85          # end posts inset from the rail ends
    POST_TOP = 0.95

    # Concrete feet, bottom at z 0.
    for x in (-POST_X, 0, POST_X):
        k.box(f"foot{int(x)}", (0.30, 0.30, 0.08), at=(x, 0, 0.04),
              mat=base, bevel=0.02)

    # Three chunky posts with teal caps.
    for x in (-POST_X, 0, POST_X):
        k.cyl(f"post{int(x)}", POST_R, POST_TOP, at=(x, 0, POST_TOP / 2),
              mat=cream, verts=16, bevel=0.015)
        k.cyl(f"cap{int(x)}", POST_R + 0.03, 0.05, at=(x, 0, POST_TOP + 0.025),
              mat=teal, verts=16, bevel=0.01)
        # Teal collars where each rail passes through the post.
        for z in (RAIL_TOP, RAIL_LOW):
            k.torus(f"collar{int(x)}{int(z*100)}", POST_R + 0.02, 0.022,
                    at=(x, 0, z), mat=teal)

    # Two rounded rails, full 4 m span, with teal tip caps at both ends.
    for name, z in (("rail_top", RAIL_TOP), ("rail_low", RAIL_LOW)):
        k.cyl(name, RAIL_R, 4.0, at=(0, 0, z), rot=(0, 90, 0),
              mat=cream, verts=16, bevel=0.012)
        for s in (-1, 1):
            k.cyl(f"{name}_tip{s}", RAIL_R + 0.015, 0.12,
                  at=(s * 1.94, 0, z), rot=(0, 90, 0), mat=teal,
                  verts=16, bevel=0.01)
