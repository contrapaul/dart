"""Game arcade: two-storey shop, glowing entrance, panel facade, marquee, billboard."""
import math

W, D, TOP = 9.7, 8.7, 5.5   # body; roof slab and billboard make 10.0 x 9.0, top at 8.0


def build(k):
    wall = k.mat("wall", k.PURPLE_L, "concrete", colour2="#b18ae6", wear=0.3)
    trim = k.mat("trim", k.CREAM, "plastic", wear=0.3)
    base = k.mat("base", k.CONCRETE, "concrete")
    dark = k.mat("dark", k.INK, "plastic")
    steel = k.mat("steel", k.STEEL, "metal")
    tealb = k.mat("tealband", k.TEAL, "stripes", colour2=k.TEAL_D)
    eglow = k.mat("eglow", k.CORE, "glow", glow=1)
    bulb = k.mat("bulb", k.CORE, "glow", glow=3)
    glass = k.mat("glass", k.GLASS, "plastic", rough=0.15)
    gm = [k.mat(f"glow{i}", c, "glow", glow=2) for i, c in enumerate(
        (k.ORANGE, k.TEAL, k.PURPLE_D, k.CORE, k.LIME))]
    cab = [k.mat(f"cab{i}", c, "plastic", wear=0.3) for i, c in enumerate(
        (k.PURPLE_D, k.TEAL, k.ORANGE))]

    X, Y = W / 2, D / 2
    plinth = k.box("plinth", (W + 0.2, D + 0.2, 0.3), at=(0, 0, 0.15), mat=base, bevel=0.03)
    walls = k.box("walls", (W, D, TOP - 0.3), at=(0, 0, 0.3 + (TOP - 0.3) / 2), mat=wall, bevel=0.05)
    k.cut(plinth, k.box("entry_cut2", (6.2, 0.5, 0.5), at=(0, Y, 0.15)))
    k.box("floor", (W - 0.4, D, 0.08), at=(0, 0, 0.34), mat=dark)
    k.box("band", (W + 0.12, D + 0.12, 0.2), at=(0, 0, 3.6), mat=trim, bevel=0.03)
    k.box("roof", (W + 0.3, D + 0.3, 0.3), at=(0, 0, TOP + 0.15), mat=trim, bevel=0.04)

    # Wide open entrance: 6 m wide, 3.2 m tall, cut 2.5 m deep into the body.
    k.cut(walls, k.box("entry_cut", (6.0, 2.75, 3.25), at=(0, 3.225, 1.875)))
    k.box("eg_back", (6.0, 0.1, 3.2), at=(0, 1.9, 1.9), mat=eglow)
    k.box("eg_ceil", (6.0, 2.5, 0.1), at=(0, 3.1, 3.45), mat=eglow)

    # Two rows of arcade cabinets inside, screens facing the entrance (+Y).
    for r, cy in enumerate((2.35, 3.45)):
        for j, x in enumerate((-2.25, -0.75, 0.75, 2.25)):
            n = f"cab{r}{j}"
            k.box(n, (0.7, 0.7, 1.7), at=(x, cy, 0.38 + 0.85), mat=cab[(r + j) % 3], bevel=0.03)
            k.box(n + "s", (0.45, 0.06, 0.35), at=(x, cy + 0.36, 1.45), mat=gm[(r * 2 + j) % 5])

    # Jambs and marquee bulbs round the big opening.
    for s in (-1, 1):
        k.box(f"jamb{s}", (0.3, 0.3, 3.2), at=(s * 3.15, Y - 0.05, 1.9), mat=trim, bevel=0.02)
    for i in range(-4, 5):
        k.sphere(f"bulbT{i}", 0.08, at=(i * 0.78, 4.47, 3.6), mat=bulb, segments=8)
    for s in (-1, 1):
        for j, z in enumerate((0.7, 1.3, 1.9, 2.5, 3.1)):
            k.sphere(f"bulbJ{s}{j}", 0.08, at=(s * 3.15, 4.47, z), mat=bulb, segments=8)

    # Glowing shape helper: faces outward along n, built big at s scale.
    def star_pts(r1, r2):
        return [( (r1 if i % 2 == 0 else r2) * math.cos(math.pi / 2 + i * math.pi / 5),
                 (r1 if i % 2 == 0 else r2) * math.sin(math.pi / 2 + i * math.pi / 5))
                for i in range(10)]

    def gshape(name, kind, at, n, m, s):
        if kind == "star":
            rz = {"+y": 0, "-y": 180, "+x": -90, "-x": 90}[n]
            k.prism(name, star_pts(0.34 * s, 0.15 * s), 0.12, at=at, rot=(0, 0, rz), mat=m)
        elif kind == "circle":
            rot = (90, 0, 0) if n in ("+y", "-y") else (0, 90, 0)
            k.cyl(name, 0.3 * s, 0.12, at=at, rot=rot, mat=m, verts=12)
        else:
            front = n in ("+y", "-y")
            k.box(name, (0.52 * s, 0.12, 0.52 * s) if front else (0.12, 0.52 * s, 0.52 * s),
                  at=at, rot=(0, 45, 0) if front else (45, 0, 0), mat=m, bevel=0.02)

    # Facade: grid of glowing shaped panels above the band, kept from revision 1.
    i = 0
    for z, row in ((4.15, ("star", "circle", "diamond", "circle", "star")),
                   (5.0, ("circle", "diamond", "star", "diamond", "circle"))):
        for x, kind in zip((-3.2, -1.6, 0.0, 1.6, 3.2), row):
            k.box(f"fb{i}", (0.8, 0.06, 0.8), at=(x, Y + 0.01, z), mat=dark, bevel=0.02)
            gshape(f"fp{i}", kind, (x, Y + 0.08, z), "+y", gm[i % 5], 1.0)
            i += 1

    # Each side: a column of three small glowing panels and a teal stripe band.
    for s, n in ((1, "+x"), (-1, "-x")):
        k.box(f"tealb{s}", (0.14, 8.0, 0.35), at=(s * (X + 0.04), 0, 4.55), mat=tealb, bevel=0.02)
        for j, (z, kind) in enumerate(((1.3, "star"), (2.1, "circle"), (2.9, "diamond"))):
            k.box(f"sb{s}{j}", (0.06, 0.55, 0.55), at=(s * (X + 0.01), 0, z), mat=dark, bevel=0.02)
            gshape(f"sp{s}{j}", kind, (s * (X + 0.08), 0, z), n, gm[(j + (s > 0)) % 5], 0.6)

    # Back (-Y): a door, two windows, two air conditioner units.
    k.cut(walls, k.box("door_cut", (1.7, 0.5, 2.6), at=(1.6, -Y, 1.55)))
    k.box("door", (1.5, 0.08, 2.4), at=(1.6, -Y + 0.18, 1.55), mat=cab[1], bevel=0.02)
    k.box("door_knob", (0.06, 0.1, 0.06), at=(1.0, -Y + 0.1, 1.4), mat=dark)
    for s in (-1, 1):
        k.box(f"door_j{s}", (0.12, 0.14, 2.6), at=(1.6 + s * 0.9, -Y - 0.02, 1.55), mat=trim, bevel=0.02)
    k.box("door_head", (2.0, 0.14, 0.12), at=(1.6, -Y - 0.02, 2.9), mat=trim, bevel=0.02)
    for wz in (1.7, 4.4):
        k.cut(walls, k.box(f"bw_cut{wz}", (1.5, 0.44, 1.3), at=(-1.6, -Y, wz)))
        k.box(f"bw_g{wz}", (1.4, 0.05, 1.2), at=(-1.6, -Y + 0.16, wz), mat=glass)
        k.box(f"bw_h{wz}", (1.7, 0.12, 0.1), at=(-1.6, -Y - 0.02, wz + 0.7), mat=trim, bevel=0.02)
        k.box(f"bw_s{wz}", (1.74, 0.22, 0.1), at=(-1.6, -Y - 0.06, wz - 0.7), mat=trim, bevel=0.02)
    for i, az in enumerate((1.3, 4.3)):
        k.box(f"ac{i}", (0.5, 0.35, 0.65), at=(3.6, -Y - 0.15, az), mat=trim, bevel=0.04)
        k.cyl(f"ac_f{i}", 0.2, 0.05, at=(3.6, -Y - 0.35, az), rot=(90, 0, 0), mat=dark, verts=12)

    # Billboard: 7 x 2.2 m face on a steel lattice frame at the front roof edge.
    bz, by = TOP + 0.3, 4.15
    for s in (-1, 1):
        for yy in (by, by - 0.8):
            k.box(f"bbl{s}{yy}", (0.14, 0.14, 2.2), at=(s * 3.3, yy, bz + 1.1), mat=steel, bevel=0.01)
        for zz in (bz + 0.5, bz + 1.7):
            k.box(f"bbr{s}{zz}", (0.1, 0.8, 0.1), at=(s * 3.3, by - 0.4, zz), mat=steel)
    k.box("bb_face", (7.0, 0.12, 2.2), at=(0, by + 0.13, bz + 1.1), mat=dark, bevel=0.02)
    for j, (x, kind) in enumerate(zip((-2.4, -1.2, 0.0, 1.2, 2.4),
                                       ("star", "circle", "diamond", "circle", "star"))):
        gshape(f"bb_s{j}", kind, (x, by + 0.25, bz + 1.1), "+y", gm[(j + 2) % 5], 1.5)
