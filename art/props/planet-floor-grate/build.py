"""Floor grate: a 4 x 4 x 0.3 m tiling panel for the Foamer planet.

A gunmetal frame with a grid of bars over a glowing mint sludge plane,
and a lime hazard stripe border along the top edge. Exactly 4 m square
so it tiles on the grid.
"""

W, H = 4.0, 0.3
F = 0.14  # frame width


def build(k):
    metal = k.mat("metal", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    frame = k.mat("frame", k.PL_METAL_L, "painted", wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "metal")
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    glow = k.mat("glow", k.SLUDGE_MINT, "glow", glow=2.0)
    # Base slab and the glowing sludge plane just above it.
    k.box("base", (W, W, 0.06), at=(0, 0, 0.03), mat=dark, bevel=0.02)
    k.box("sludge", (W - F * 2, W - F * 2, 0.02), at=(0, 0, 0.08), mat=glow)
    # Perimeter frame rails.
    for s in (-1, 1):
        k.box(f"rail_x{s}", (W, F, H), at=(0, s * (W / 2 - F / 2), H / 2), mat=frame, bevel=0.03)
        k.box(f"rail_y{s}", (F, W - F * 2, H), at=(s * (W / 2 - F / 2), 0, H / 2), mat=frame, bevel=0.03)
    # Lime stripe border on top of the frame.
    for s in (-1, 1):
        k.box(f"trim_x{s}", (W, F, 0.04), at=(0, s * (W / 2 - F / 2), H - 0.02), mat=stripe, bevel=0.01)
        k.box(f"trim_y{s}", (F, W - F * 2, 0.04), at=(s * (W / 2 - F / 2), 0, H - 0.02), mat=stripe, bevel=0.01)
    # Grid bars every 0.5 m, sitting on the sludge plane.
    inner = W - F * 2
    for i in range(7):
        p = -inner / 2 + (i + 1) * 0.5
        k.box(f"bar_x{i}", (inner, 0.06, 0.12), at=(0, p, 0.14), mat=metal, bevel=0.02)
        k.box(f"bar_y{i}", (0.06, inner, 0.12), at=(p, 0, 0.14), mat=metal, bevel=0.02)
    # Bolts on the frame at the corners and mid edges.
    for x in (-W / 2 + F / 2, 0.0, W / 2 - F / 2):
        for y in (-W / 2 + F / 2, 0.0, W / 2 - F / 2):
            if x == 0.0 and y == 0.0:
                continue
            k.cyl(f"bolt_{x:+.1f}_{y:+.1f}", 0.045, 0.04, at=(x, y, H - 0.025), mat=dark, verts=12)
