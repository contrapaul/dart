"""Rooftop billboard: steel lattice frame on legs, blank board with
colourful shapes (sunburst and stars, no letters), floodlights on arms.
6.0 x 1.0 x 4.5 m, front faces +Y, large class."""
import math


def star_pts(n, r1, r2):
    pts = []
    for i in range(2 * n):
        a = math.pi / 2 + i * math.pi / n
        r = r1 if i % 2 == 0 else r2
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def build(k):
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    board = k.mat("board", k.CREAM, "plastic")
    concrete = k.mat("base", k.CONCRETE, "concrete")
    glow = k.mat("lamp", k.CORE, "glow", glow=2)
    trim = k.mat("trim", k.TEAL_D, "painted", wear=0.3)
    red = k.mat("red", k.RED, "plastic")
    teal = k.mat("teal", k.TEAL, "plastic")
    orange = k.mat("orange", k.ORANGE, "plastic")

    # Board: 5.6 wide, 2.5 tall, z 1.8 to 4.3, front face at y +0.06.
    k.box("board", (5.6, 0.12, 2.5), at=(0, 0, 3.05), mat=board, bevel=0.02)
    # Legs and feet.
    for s in (-1, 1):
        k.box(f"leg{s}", (0.16, 0.16, 2.4), at=(s * 2.4, -0.28, 1.2), mat=steel, bevel=0.02)
        k.box(f"foot{s}", (0.44, 0.44, 0.1), at=(s * 2.4, -0.28, 0.05), mat=concrete, bevel=0.02)
    # Cross brace between the legs.
    k.box("brace", (4.8, 0.12, 0.12), at=(0, -0.28, 1.2), mat=steel, bevel=0.02)
    # Lattice behind the board: posts and rails.
    for x in (-2.4, 0, 2.4):
        k.box(f"post{x}", (0.1, 0.1, 2.7), at=(x, -0.28, 2.95), mat=steel, bevel=0.01)
    for z in (2.0, 3.0, 4.1):
        k.box(f"rail{z}", (5.4, 0.1, 0.1), at=(0, -0.28, z), mat=steel, bevel=0.01)
    # Top cap rail.
    k.box("cap", (5.8, 0.3, 0.14), at=(0, -0.15, 4.37), mat=steel, bevel=0.02)
    # Floodlight arms and heads.
    for s in (-1, 1):
        k.pipe(f"arm{s}", [(s * 1.7, -0.28, 4.4), (s * 1.7, 0.1, 4.42), (s * 1.7, 0.28, 4.34)],
               0.045, mat=steel)
        head = k.cyl(f"head{s}", 0.14, 0.22, at=(s * 1.7, 0.3, 4.32), rot=(115, 0, 0), mat=steel, verts=12)
        k.cyl(f"lens{s}", 0.11, 0.05, at=(s * 1.7, 0.21, 4.27), rot=(115, 0, 0), mat=glow, verts=12)
    # Board frame trim on the front face.
    for z in (1.87, 4.23):
        k.box(f"trimh{z}", (5.72, 0.06, 0.14), at=(0, 0.09, z), mat=trim, bevel=0.01)
    for x in (-2.74, 2.74):
        k.box(f"trimv{x}", (0.14, 0.06, 2.62), at=(x, 0.09, 3.05), mat=trim, bevel=0.01)
    # Sunburst and stars on the board, no letters.
    k.prism("sunburst", star_pts(12, 0.95, 0.55), 0.06, at=(-1.3, 0.09, 3.05), mat=red)
    k.prism("star_a", star_pts(5, 0.45, 0.21), 0.06, at=(1.15, 0.09, 3.5), mat=teal)
    k.prism("star_b", star_pts(5, 0.3, 0.14), 0.06, at=(1.95, 0.09, 2.45), mat=orange)
    # Three colour dots in a row.
    for i, m in enumerate((orange, teal, red)):
        k.cyl(f"dot{i}", 0.13, 0.05, at=(0.15 + i * 0.55, 0.08, 2.35), rot=(90, 0, 0), mat=m, verts=12)
    # Diagonal braces on the back lattice.
    k.box("diag_a", (5.2, 0.08, 0.08), at=(0, -0.28, 1.0), rot=(0, -21, 0), mat=steel)
    k.box("diag_b", (5.2, 0.08, 0.08), at=(0, -0.28, 1.0), rot=(0, 21, 0), mat=steel)
    # Bolts on the cross brace.
    for x in (-1.9, -0.65, 0.65, 1.9):
        k.cyl(f"bolt{x}", 0.035, 0.06, at=(x, -0.2, 1.2), rot=(90, 0, 0), mat=steel, verts=8)
