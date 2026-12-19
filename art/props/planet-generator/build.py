"""Small generator: gunmetal box on skids, teal motor end, glowing gauge.
Claude's review: the gauge is off centre and the bolts in a row of five,
so the motor end does not read as a face; a real exhaust stack and a pale
foam puff on the roof."""


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    light = k.mat("light", k.PL_METAL_L, "metal")
    teal = k.mat("teal", k.TEAL, "painted", wear=0.2)
    purple = k.mat("purple", k.PURPLE, "painted", wear=0.2)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    gauge = k.mat("gauge", k.SLUDGE_MINT, "glow", glow=2.5)
    foam = k.mat("foam", "#d8fff4", "foam")

    for s in (-1, 1):
        k.box(f"skid{s}", (2.0, 0.16, 0.14), at=(0, s * 0.48, 0.07), mat=dark, bevel=0.03)
        k.box(f"foot{s}", (0.18, 0.2, 0.08), at=(-0.85, s * 0.48, 0.04), mat=dark, bevel=0.02)
        k.box(f"footb{s}", (0.18, 0.2, 0.08), at=(0.85, s * 0.48, 0.04), mat=dark, bevel=0.02)
    k.box("body", (1.7, 1.0, 1.1), at=(0, -0.08, 0.69), mat=panel, bevel=0.05)
    k.box("motor", (1.7, 0.2, 1.1), at=(0, 0.52, 0.69), mat=teal, bevel=0.05)
    k.box("top", (1.74, 1.06, 0.12), at=(0, -0.02, 1.3), mat=purple, bevel=0.03)
    k.box("base_band", (1.74, 1.06, 0.16), at=(0, -0.02, 0.22), mat=dark, bevel=0.02)
    k.box("stripe_band", (1.74, 1.08, 0.12), at=(0, -0.02, 0.36), mat=stripe, bevel=0.02)
    for s in (-1, 1):
        k.box(f"vent{s}", (0.06, 0.55, 0.45), at=(s * 0.86, -0.08, 0.75), mat=dark, bevel=0.02)
        for i in range(3):
            k.box(f"ventbar{s}{i}", (0.05, 0.45, 0.06), at=(s * 0.89, -0.08, 0.6 + i * 0.15), mat=light, bevel=0.01)
    for x in (-0.7, -0.35, 0.0, 0.35, 0.7):
        k.cyl(f"bolt{x}", 0.035, 0.05, at=(x, 0.64, 1.2), rot=(90, 0, 0), mat=light, verts=8)
    k.box("rear_vent", (0.6, 0.06, 0.4), at=(0.45, -0.6, 0.75), mat=dark, bevel=0.02)
    for i in range(3):
        k.box(f"rear_bar{i}", (0.5, 0.05, 0.06), at=(0.45, -0.63, 0.62 + i * 0.13), mat=light, bevel=0.01)
    k.box("handle", (0.08, 0.06, 0.4), at=(0.62, 0.64, 0.75), mat=light, bevel=0.02)
    k.cyl("exhaust_ring", 0.13, 0.06, at=(-0.6, -0.1, 1.68), mat=dark, verts=16, bevel=0.01)
    k.box("gauge_frame", (0.62, 0.06, 0.46), at=(-0.35, 0.64, 0.8), mat=light, bevel=0.02)
    k.box("gauge", (0.5, 0.04, 0.34), at=(-0.35, 0.67, 0.8), mat=gauge, bevel=0.02)
    k.cyl("exhaust", 0.09, 0.36, at=(-0.6, -0.1, 1.52), mat=light, verts=16, bevel=0.02)
    k.sphere("puff", 0.26, at=(-0.48, -0.1, 1.98), mat=foam, segments=12, scale=(1.4, 1.1, 0.4))
    k.pipe("cable", [(-0.85, -0.1, 0.9), (-0.94, -0.1, 0.9), (-0.94, -0.1, 0.18)], 0.06, mat=dark)
