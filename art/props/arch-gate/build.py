"""Big archway: two concrete pillars with a 13 block semicircular arch,
orange keystone and orange pillar caps. Opening 5 m wide, 5 m tall."""
import math


def build(k):
    wall = k.mat("wall", k.CONCRETE, "panel", colour2=k.CONCRETE_D)
    skirt = k.mat("skirt", k.STEEL_D, "painted", wear=0.4)
    cap = k.mat("cap", k.TEAL, "painted")
    orange = k.mat("orange", k.ORANGE, "plastic")
    bolt = k.mat("bolt", k.STEEL_L, "metal")

    # Two pillars, 1.0 x 1.2 x 3.5 m, inner faces at x = +-2.5 (5 m opening).
    for s in (-1, 1):
        x = s * 3.0
        k.box(f"core{s}", (1.0, 1.12, 3.5), at=(x, 0, 1.75), mat=wall, bevel=0.02)
        k.box(f"skirt{s}", (1.0, 1.2, 0.5), at=(x, 0, 0.25), mat=skirt, bevel=0.02)
        k.box(f"capstrip{s}", (1.0, 1.2, 0.08), at=(x, 0, 0.54), mat=cap, bevel=0.01)
        # Orange cap on the pillar top where the arch starts.
        k.box(f"ocap{s}", (1.0, 1.2, 0.2), at=(x, 0, 3.45), mat=orange, bevel=0.02)
        # Bolt heads on the front (+Y) and back faces of the core.
        for y in (0.58, -0.58):
            for dx in (-0.25, 0.25):
                for z in (0.85, 1.55):
                    k.cyl(f"bolt{s}{y:+.2f}{dx:+.2f}{z:.2f}", 0.05, 0.04,
                          at=(x + dx, y, z), rot=(90, 0, 0), mat=bolt, verts=12)

    # The arch: 13 boxes round a half circle centred at (0, 0, 2.5),
    # inner radius 2.5, outer 3.48. The middle block is the keystone.
    for i in range(13):
        a = i * 15  # degrees, 0 to 180
        cx = 3.0 * math.cos(a * math.pi / 180)
        cz = 2.5 + 3.0 * math.sin(a * math.pi / 180)
        if i == 6:
            k.box("keystone", (1.0, 1.2, 1.2), at=(cx, 0, cz),
                  rot=(0, -a, 0), mat=orange, bevel=0.02)
        else:
            k.box(f"voussoir{a:03d}", (0.96, 1.2, 0.9), at=(cx, 0, cz),
                  rot=(0, -a, 0), mat=wall, bevel=0.02)
