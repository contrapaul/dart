"""Guard booth: teal panelled body, windows on all four sides above the waist,
a wood door on the front (+Y) flanked by two narrow windows, flat overhanging
roof with a fascia and a small vent, concrete skirting."""


def build(k):
    wall = k.mat("wall", k.TEAL, "panel", colour2=k.TEAL_D)
    trim = k.mat("trim", k.ORANGE, "plastic")
    steel = k.mat("steel", k.STEEL_D, "painted")
    glass = k.mat("glass", k.SKY, "plastic")
    door = k.mat("door", k.WOOD, "wood", colour2=k.WOOD_D)
    doorpanel = k.mat("doorpanel", k.WOOD_D, "plastic")
    skirt = k.mat("skirt", k.CONCRETE, "concrete")
    roof = k.mat("roof", k.CHARCOAL, "plastic")

    # Body: 2.0 x 2.0 footprint, walls up to z 2.55.
    body = k.box("body", (2.0, 2.0, 2.55), at=(0, 0, 1.275), mat=wall, bevel=0.03)

    # Window openings, z 1.2..2.2 (above waist), cut 0.2 m deep.
    # Back and sides: one wide window each.
    k.cut(body, k.box("cw-back", (1.4, 0.3, 1.0), at=(0, -0.95, 1.7), mat=wall))
    k.cut(body, k.box("cw-left", (0.3, 1.4, 1.0), at=(-0.95, 0, 1.7), mat=wall))
    k.cut(body, k.box("cw-right", (0.3, 1.4, 1.0), at=(0.95, 0, 1.7), mat=wall))
    # Front: two narrow windows flanking the door.
    for s in (-1, 1):
        k.cut(body, k.box(f"cw-front{s}", (0.30, 0.3, 1.0), at=(s * 0.685, 0.95, 1.7), mat=wall))
    # Door opening on the front, clear down to the floor.
    k.cut(body, k.box("door-cut", (0.9, 0.3, 2.1), at=(0, 0.95, 1.05), mat=wall))

    # Window frames (plate behind) and glass panes (in front of the plate).
    k.box("fr-back", (1.5, 0.06, 1.1), at=(0, -0.87, 1.7), mat=steel, bevel=0.01)
    k.box("gl-back", (1.34, 0.04, 0.94), at=(0, -0.94, 1.7), mat=glass)
    for s in (-1, 1):
        k.box(f"fr-side{s}", (0.06, 1.5, 1.1), at=(s * 0.87, 0, 1.7), mat=steel, bevel=0.01)
        k.box(f"gl-side{s}", (0.04, 1.34, 0.94), at=(s * 0.94, 0, 1.7), mat=glass)
        k.box(f"fr-front{s}", (0.38, 0.06, 1.08), at=(s * 0.685, 0.87, 1.7), mat=steel, bevel=0.01)
        k.box(f"gl-front{s}", (0.26, 0.04, 0.94), at=(s * 0.685, 0.94, 1.7), mat=glass)

    # Door: wood panel with two raised panels, kick plate and handle.
    k.box("door", (0.84, 0.06, 2.0), at=(0, 0.95, 1.0), mat=door, bevel=0.015)
    k.box("door-p1", (0.6, 0.03, 0.75), at=(0, 0.995, 0.55), mat=doorpanel, bevel=0.01)
    k.box("door-p2", (0.6, 0.03, 0.75), at=(0, 0.995, 1.5), mat=doorpanel, bevel=0.01)
    k.box("door-kick", (0.7, 0.02, 0.22), at=(0, 0.99, 0.13), mat=steel)
    k.sphere("door-handle", 0.04, at=(0.3, 1.0, 1.0), mat=steel, segments=10)
    # Door frame: jambs and header in orange trim.
    for s in (-1, 1):
        k.box(f"door-jamb{s}", (0.07, 0.12, 2.1), at=(s * 0.485, 0.97, 1.05), mat=trim, bevel=0.01)
    k.box("door-head", (1.04, 0.12, 0.07), at=(0, 0.97, 2.135), mat=trim, bevel=0.01)

    # Corner posts.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"post{sx}{sy}", (0.16, 0.16, 2.55), at=(sx * 0.92, sy * 0.92, 1.275),
                  mat=steel, bevel=0.02)

    # Concrete skirting; the front is split so the doorway stays clear.
    k.box("sk-back", (2.16, 0.16, 0.16), at=(0, -1.0, 0.08), mat=skirt, bevel=0.02)
    for s in (-1, 1):
        k.box(f"sk-side{s}", (0.16, 2.16, 0.16), at=(s * 1.0, 0, 0.08), mat=skirt, bevel=0.02)
        k.box(f"sk-front{s}", (0.63, 0.16, 0.16), at=(s * 0.765, 1.0, 0.08), mat=skirt, bevel=0.02)

    # Flat overhanging roof: fascia, slab, raised cap and a vent.
    k.box("roof-fascia", (2.36, 2.36, 0.14), at=(0, 0, 2.62), mat=steel, bevel=0.03)
    k.box("roof-slab", (2.16, 2.16, 0.11), at=(0, 0, 2.745), mat=roof, bevel=0.02)
    k.box("roof-cap", (1.3, 1.3, 0.08), at=(0, 0, 2.84), mat=roof, bevel=0.02)
    k.cyl("roof-vent", 0.09, 0.1, at=(0.85, 0.85, 2.85), mat=steel, verts=12)

    # A little service box low on the left side, and a vent high on the back.
    k.box("svc-box", (0.08, 0.3, 0.4), at=(-1.04, 0.8, 0.7), mat=steel, bevel=0.01)
    k.box("back-vent", (0.5, 0.08, 0.22), at=(0, -1.04, 2.32), mat=steel, bevel=0.01)