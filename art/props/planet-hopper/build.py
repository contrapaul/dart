"""Foam hopper: square gunmetal funnel on four legs, chute 1.2 m up."""


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    light = k.mat("light", k.PL_METAL_L, "metal")
    purple = k.mat("purple", k.PURPLE_D, "painted", wear=0.3)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    foam = k.mat("foam", k.PURPLE, "foam")
    foam2 = k.mat("foam2", k.LIME, "foam")
    # Four legs from the ground to the funnel rim, at its corners.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"leg{sx}{sy}", (0.24, 0.24, 4.1), at=(sx * 1.35, sy * 1.35, 2.05), mat=dark, bevel=0.03)
            k.box(f"foot{sx}{sy}", (0.55, 0.55, 0.18), at=(sx * 1.35, sy * 1.35, 0.09), mat=dark, bevel=0.05)
    # Cross braces between legs, front and back, and sides.
    for sy in (-1, 1):
        k.box(f"brace_y{sy}", (2.7, 0.12, 0.18), at=(0, sy * 1.35, 0.55), mat=dark, bevel=0.02)
    for sx in (-1, 1):
        k.box(f"brace_x{sx}", (0.12, 2.7, 0.18), at=(sx * 1.35, 0, 0.55), mat=dark, bevel=0.02)
    # The chute, bottom at 1.2 m.
    k.box("chute", (1.1, 1.1, 0.8), at=(0, 0, 1.6), mat=panel, bevel=0.04)
    k.box("chute_rim", (1.3, 1.3, 0.14), at=(0, 0, 2.03), mat=stripe, bevel=0.02)
    # Square funnel: 4-sided lathe, turned 45 degrees so faces face +Y etc.
    k.lathe("funnel", [(0.78, 0.0), (1.98, 2.0)], at=(0, 0, 2.1), rot=(0, 0, 45), mat=panel, verts=4)
    # Open rim: a square frame 0.15 m wide, top at z 4.2, plus stripe band.
    for s in (-1, 1):
        k.box(f"rim_x{s}", (2.9, 0.15, 0.2), at=(0, s * 1.375, 4.1), mat=purple, bevel=0.02)
        k.box(f"rim_y{s}", (0.15, 2.9, 0.2), at=(s * 1.375, 0, 4.1), mat=purple, bevel=0.02)
    k.box("stripe_top", (2.9, 2.9, 0.18), at=(0, 0, 3.95), mat=stripe, bevel=0.02)
    for z, half in ((2.5, 0.95), (3.4, 1.25)):
        for s in (-1, 1):
            k.box(f"band_x{s}_{z}", (2 * half + 0.06, 0.08, 0.2), at=(0, s * half, z), mat=purple, bevel=0.02)
            k.box(f"band_y{s}_{z}", (0.08, 2 * half + 0.06, 0.2), at=(s * half, 0, z), mat=purple, bevel=0.02)
            for x in (-half + 0.2, 0.0, half - 0.2):
                k.cyl(f"rivet_x{s}_{z}_{x:+.1f}", 0.045, 0.06, at=(x, s * (half + 0.03), z), rot=(90, 0, 0), mat=light, verts=8)
    # Sludge lamps on the front legs and the chute, in metal rings.
    lamp = k.mat("lamp", k.SLUDGE, "glow", glow=2.5)
    for x in (-1.25, 1.25):
        k.cyl(f"lamp_ring{x:+.2f}", 0.18, 0.08, at=(x, 1.38, 1.7), rot=(90, 0, 0), mat=light, verts=16, bevel=0.02)
        k.sphere(f"lamp{x:+.2f}", 0.13, at=(x, 1.38, 1.7), mat=lamp, segments=12, scale=(1, 0.5, 1))
    k.cyl("chute_lamp_ring", 0.2, 0.08, at=(0, 0.58, 1.6), rot=(90, 0, 0), mat=light, verts=16, bevel=0.02)
    k.sphere("chute_lamp", 0.15, at=(0, 0.58, 1.6), mat=lamp, segments=12, scale=(1, 0.5, 1))
    # Foam heaped inside and above the open rim.
    k.foam_growth("load", (2.4, 2.4, 0.9), at=(0, 0, 3.9), mat=foam, seed=4, count=12)
    k.foam_growth("load2", (1.2, 1.2, 0.5), at=(0, 0, 4.0), mat=foam2, seed=7, count=6)
