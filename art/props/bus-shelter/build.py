"""Bus shelter: a teal steel frame with concrete feet, a flat roof with an
orange front fascia, back and side panels, a wooden bench inside and a
glowing tube light under the roof. Front is open at +Y."""


def build(k):
    frame = k.mat("frame", k.TEAL, "painted")
    panel = k.mat("panel", k.TEAL, "panel")
    trim = k.mat("trim", k.TEAL_D, "painted")
    base = k.mat("base", k.CONCRETE, "concrete")
    accent = k.mat("accent", k.ORANGE, "painted")
    steel = k.mat("steel", k.STEEL, "metal")
    wood = k.mat("wood", k.SAND, "wood", colour2=k.CONCRETE_D)
    cream = k.mat("cream", k.CREAM, "plastic")
    glow = k.mat("glow", k.CORE, "glow", glow=3)

    # Roof slab, top at z 2.6, with the front and back fascia bands filling
    # the rest of the 1.6 m depth.
    k.box("roof", (3.5, 1.44, 0.14), at=(0, 0, 2.53), mat=trim, bevel=0.03)
    k.box("fascia_front", (3.5, 0.08, 0.16), at=(0, 0.76, 2.52), mat=accent, bevel=0.02)
    k.box("fascia_back", (3.5, 0.08, 0.16), at=(0, -0.76, 2.52), mat=trim, bevel=0.02)

    # Four corner posts on concrete feet, posts from z 0.14 to the roof.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"foot{sx}{sy}", (0.24, 0.24, 0.14), at=(sx * 1.63, sy * 0.68, 0.07),
                  mat=base, bevel=0.03)
            k.box(f"post{sx}{sy}", (0.12, 0.12, 2.32), at=(sx * 1.69, sy * 0.74, 1.30),
                  mat=frame, bevel=0.02)

    # Back panel in two parts with an orange band between, plus a steel
    # kick plate at the bottom and a row of bolts on the upper part.
    k.box("back_low", (3.26, 0.08, 1.66), at=(0, -0.74, 0.97), mat=panel, bevel=0.02)
    k.box("back_band", (3.26, 0.10, 0.10), at=(0, -0.74, 1.85), mat=accent, bevel=0.01)
    k.box("back_up", (3.26, 0.08, 0.56), at=(0, -0.74, 2.18), mat=panel, bevel=0.02)
    k.box("kick", (3.26, 0.10, 0.25), at=(0, -0.74, 0.265), mat=steel, bevel=0.01)
    for i, x in enumerate((-1.2, -0.72, -0.24, 0.24, 0.72, 1.2)):
        k.cyl(f"bolt{i}", 0.025, 0.03, at=(x, -0.785, 2.18), rot=(90, 0, 0),
              mat=steel, verts=12)

    # Side panels between the posts, with an orange band at the same height
    # as the back band, flush with the post outer faces.
    for sx in (-1, 1):
        k.box(f"side{sx}", (0.08, 1.36, 2.32), at=(sx * 1.69, 0, 1.30), mat=panel, bevel=0.02)
        k.box(f"side_band{sx}", (0.03, 1.36, 0.10), at=(sx * 1.735, 0, 1.85),
              mat=accent, bevel=0.005)

    # Bench: three wooden slats on two steel legs, inside against the back.
    for i, y in enumerate((-0.58, -0.44, -0.30)):
        k.box(f"slat{i}", (2.6, 0.13, 0.06), at=(0, y, 0.45), mat=wood, bevel=0.01)
    for sx in (-1, 1):
        k.box(f"leg{sx}", (0.10, 0.40, 0.42), at=(sx * 1.1, -0.44, 0.21),
              mat=steel, bevel=0.015)

    # A plain cream sign board hanging under the front of the roof, and a
    # glowing tube light under the roof centre.
    for sx in (-1, 1):
        k.box(f"hanger{sx}", (0.05, 0.05, 0.15), at=(sx * 0.35, 0.75, 2.385),
              mat=steel, bevel=0.005)
    k.box("sign", (0.9, 0.06, 0.35), at=(0, 0.75, 2.135), mat=cream, bevel=0.015)
    k.cyl("light", 0.035, 2.4, at=(0, -0.1, 2.425), rot=(0, 90, 0), mat=glow, verts=12)
