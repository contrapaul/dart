"""City sign tower: a vertical shop sign that sticks OUT from a wall. The
broad faces look along X (to the street both ways), the narrow edge points
to the front (+Y). A steel bracket at the back (-Y) hangs it on the wall,
the panel carries a stack of glowing coloured blocks with simple shapes,
no letters."""


def build(k):
    steel = k.mat("steel", k.STEEL, "metal", wear=0.4)
    body = k.mat("body", k.NAVY, "painted", wear=0.3)
    trim = k.mat("trim", k.CREAM, "plastic", wear=0.3)
    dark = k.mat("dark", k.INK, "plastic")
    glow = {c: k.mat(f"glow_{c}", col, "glow", glow=1.5) for c, col in
            (("red", k.RED), ("orange", k.ORANGE), ("lime", k.LIME), ("teal", k.TEAL))}

    # Panel: 0.25 thick (x), 0.8 deep (y), 4.2 tall, bottom at z 0, shifted
    # forward so the bracket fits behind it inside the bounding box.
    k.box("panel", (0.25, 0.8, 4.2), at=(0, 0.15, 2.1), mat=body, bevel=0.03)
    # Cream trim on the narrow edges, a cap and a low band.
    for s in (-1, 1):
        k.box(f"trim{s}", (0.27, 0.06, 4.1), at=(0, 0.15 + s * 0.38, 2.1), mat=trim, bevel=0.02)
    k.box("cap", (0.33, 0.88, 0.18), at=(0, 0.15, 4.29), mat=trim, bevel=0.03)
    k.box("band_lo", (0.33, 0.88, 0.25), at=(0, 0.15, 0.305), mat=trim, bevel=0.02)

    # Stacked glowing blocks with simple shapes on BOTH broad faces.
    cols = ("red", "orange", "lime", "teal", "orange")
    for i, c in enumerate(cols):
        z = 0.96 + i * 0.68
        for s in (-1, 1):
            k.box(f"block{i}{s}", (0.08, 0.6, 0.62), at=(s * 0.15, 0.15, z), mat=glow[c], bevel=0.02)
            if i % 2 == 0:
                k.cyl(f"dot{i}{s}", 0.16, 0.05, at=(s * 0.215, 0.15, z), rot=(0, 90, 0), mat=dark, verts=14)
            else:
                k.box(f"bar{i}{s}", (0.05, 0.44, 0.1), at=(s * 0.215, 0.15, z), mat=dark, bevel=0.01)

    # Steel wall bracket at the back (-Y): two arms ending in wall plates,
    # the plate back face on the model's -Y edge (y -0.4).
    for z in (0.6, 3.6):
        k.box(f"arm{z}", (0.08, 0.2, 0.08), at=(0, -0.25, z), mat=steel, bevel=0.01)
        k.box(f"plate{z}", (0.3, 0.05, 0.3), at=(0, -0.375, z), mat=steel, bevel=0.01)