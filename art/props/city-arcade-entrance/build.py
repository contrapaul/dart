"""Shopping arcade gate: two pillars with a lattice arch, banner and lanterns."""
import math


def build(k):
    base = k.mat("base", k.CONCRETE, "concrete")
    wall = k.mat("wall", k.WALL_CREAM, "plastic", wear=0.3)
    teal = k.mat("teal", k.TEAL, "painted")
    teal_d = k.mat("teal_d", k.TEAL_D, "painted")
    banner_m = k.mat("banner", k.ORANGE, "plastic")
    cream = k.mat("cream", k.CREAM, "plastic")
    lamp = k.mat("lamp", k.CORE, "glow", glow=2)

    # Pillars at x = +/-4.0, opening clear from x -3.5 to 3.5 down to the ground.
    for s in (-1, 1):
        k.box(f"foot{s}", (1.0, 1.16, 0.4), at=(s * 4.0, 0, 0.2), mat=base, bevel=0.03)
        k.box(f"pillar{s}", (0.95, 1.0, 5.0), at=(s * 4.0, 0, 2.9), mat=wall, bevel=0.04)
        k.box(f"band{s}", (1.0, 1.06, 0.2), at=(s * 4.0, 0, 4.5), mat=teal, bevel=0.02)
        k.box(f"cap{s}", (1.0, 1.1, 0.26), at=(s * 4.0, 0, 5.53), mat=teal, bevel=0.03)

    # The arch: a segmental arc, bottom chord springs at z 4.7, rise 1.1.
    R = 5.704
    zc = 0.296
    R2 = R + 0.85

    def zb(x):
        return zc + math.sqrt(R * R - x * x)

    def zt(x):
        return zc + math.sqrt(R2 * R2 - x * x)

    def bar(name, x1, z1, x2, z2, w, d, m):
        dx, dz = x2 - x1, z2 - z1
        L = math.hypot(dx, dz) + 0.12
        k.box(name, (L, d, w), at=((x1 + x2) / 2, 0, (z1 + z2) / 2),
              rot=(0, math.degrees(math.atan2(-dz, dx)), 0), mat=m, bevel=0.02)

    pts = [-3.5, -1.75, 0, 1.75, 3.5]
    for i in range(len(pts) - 1):
        bar(f"chord_b{i}", pts[i], zb(pts[i]), pts[i + 1], zb(pts[i + 1]), 0.2, 0.22, teal)
        bar(f"chord_t{i}", pts[i], zt(pts[i]), pts[i + 1], zt(pts[i + 1]), 0.2, 0.22, teal)
        bar(f"diag_a{i}", pts[i], zb(pts[i]), pts[i + 1], zt(pts[i + 1]), 0.1, 0.12, teal)
        bar(f"diag_b{i}", pts[i + 1], zb(pts[i + 1]), pts[i], zt(pts[i]), 0.1, 0.12, teal)
    for s in (-1, 1):
        k.box(f"end{s}", (0.22, 0.22, 1.3), at=(s * 3.5, 0, 5.3), mat=teal, bevel=0.02)

    # Banner hanging under the arch, front at +Y.
    k.box("banner", (3.4, 0.12, 0.9), at=(0, 0.22, 4.55), mat=banner_m, bevel=0.02)
    for s in (-1, 1):
        k.cyl(f"rod{s}", 0.045, 0.9, at=(s * 1.3, 0.13, 5.35), mat=teal, verts=12)
    # Shapes on the banner: two cream circles and a teal star, no letters.
    for s in (-1, 1):
        k.cyl(f"dot{s}", 0.24, 0.05, at=(s * 0.95, 0.31, 4.55), rot=(90, 0, 0), mat=cream, verts=16)
    star = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        r = 0.36 if i % 2 == 0 else 0.16
        star.append((r * math.cos(a), r * math.sin(a)))
    k.prism("star", star, 0.06, at=(0, 0.28, 4.55), mat=teal_d)

    # Lanterns hanging from the bottom chord.
    for x in (-3.15, -2.0, 2.0, 3.15):
        k.cyl(f"cord{x}", 0.04, 0.5, at=(x, 0, zb(x) - 0.3), mat=teal, verts=12)
        k.sphere(f"lantern{x}", 0.26, at=(x, 0, zb(x) - 0.73), mat=lamp, scale=(1, 1, 0.85))
