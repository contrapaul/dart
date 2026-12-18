"""Round pillar: 0.8 x 0.8 x 4.5 m column in the wall-4m family style.
Concrete shaft with four steel ribs, dark steel base ring with a teal cap
strip, orange cap ring with bolt heads, teal mid band."""


def build(k):
    shaft_mat = k.mat("shaft", k.CONCRETE, "panel", colour2=k.CONCRETE_D)
    base = k.mat("base", k.STEEL_D, "painted", wear=0.4)
    teal = k.mat("teal", k.TEAL, "painted")
    orange = k.mat("cap", k.ORANGE, "painted")
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.STEEL_L, "metal")

    # Base ring: r 0.4, 0 to 0.5 m (footprint 0.8 x 0.8).
    k.cyl("base", 0.4, 0.5, at=(0, 0, 0.25), mat=base, verts=24, bevel=0.02)
    # Teal cap strip on top of the base, slightly inset.
    k.cyl("tealstrip", 0.38, 0.08, at=(0, 0, 0.54), mat=teal, verts=24, bevel=0.01)
    # Concrete shaft: 0.58 to 4.2 m, r 0.3.
    k.cyl("shaft", 0.3, 3.62, at=(0, 0, 2.39), mat=shaft_mat, verts=24)
    # Teal band just under the cap ring, standing 0.03 proud of the shaft.
    k.cyl("tealband", 0.33, 0.12, at=(0, 0, 4.12), mat=teal, verts=24, bevel=0.01)
    # Orange cap ring: 4.2 to 4.5 m, r 0.4.
    k.cyl("cap", 0.4, 0.3, at=(0, 0, 4.35), mat=orange, verts=24, bevel=0.02)
    # Four steel ribs on the shaft, set on the diagonals, overlapping it and standing 0.03 proud.
    import math
    for a in (45, 135, 225, 315):
        r = math.radians(a)
        k.box(f"rib{a}", (0.08, 0.08, 3.62),
              at=(0.29 * math.cos(r), 0.29 * math.sin(r), 2.39),
              rot=(0, 0, a), mat=steel, bevel=0.01)
    # Bolt heads on the cap ring, N/S/E/W, flush with the ring edge so the
    # footprint stays 0.8 x 0.8.
    for i, (x, y, rot) in enumerate([(0, 0.37, (90, 0, 0)), (0, -0.37, (90, 0, 0)),
                                     (0.37, 0, (0, 90, 0)), (-0.37, 0, (0, 90, 0))]):
        k.cyl(f"capbolt{i}", 0.035, 0.06, at=(x, y, 4.35), rot=rot, mat=bolt, verts=12)
    # Bolt heads on the base ring, flush with the ring edge.
    for i, (x, y, rot) in enumerate([(0, 0.37, (90, 0, 0)), (0, -0.37, (90, 0, 0)),
                                     (0.37, 0, (0, 90, 0)), (-0.37, 0, (0, 90, 0))]):
        k.cyl(f"basebolt{i}", 0.035, 0.06, at=(x, y, 0.25), rot=rot, mat=bolt, verts=12)
