"""Cable bundle: four thick rubber cables snaking along the ground
between two metal clamps, ending in a chunky plug at +X."""


def build(k):
    teal = k.mat("teal", k.TEAL, "rubber")
    purple = k.mat("purple", k.PURPLE, "rubber")
    black = k.mat("black", k.INK, "rubber")
    metal = k.mat("metal", k.PL_METAL_L, "painted", wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)

    # Four cables, offset in Y so they lie side by side, with one bend each.
    cables = [
        (teal, 0.08, [(-1.25, -0.42, 0.09), (0.0, -0.54, 0.09), (1.28, -0.40, 0.10)]),
        (purple, 0.075, [(-1.25, -0.18, 0.08), (0.0, -0.10, 0.08), (1.28, -0.18, 0.09)]),
        (black, 0.07, [(-1.25, 0.10, 0.08), (0.0, 0.16, 0.08), (1.28, 0.09, 0.09)]),
        (teal, 0.065, [(-1.25, 0.36, 0.09), (0.0, 0.44, 0.09), (1.28, 0.34, 0.10)]),
    ]
    for i, (mat, r, pts) in enumerate(cables):
        k.pipe(f"cable{i}", pts, r, mat, verts=8, joints=False)

    # Two clamps holding the bundle: base plate, side posts, top bar.
    for cx in (-0.8, 0.5):
        k.box(f"clamp_base{cx}", (0.22, 1.05, 0.08), at=(cx, 0.0, 0.04), mat=dark, bevel=0.02)
        for s in (-1, 1):
            k.box(f"clamp_post{cx}_{s}", (0.14, 0.12, 0.38), at=(cx, s * 0.48, 0.27), mat=metal, bevel=0.02)
            k.cyl(f"bolt{cx}_{s}", 0.04, 0.06, at=(cx, s * 0.55, 0.27), rot=(90, 0, 0), mat=dark, verts=8)
        k.box(f"clamp_bar{cx}", (0.18, 1.06, 0.1), at=(cx, 0.0, 0.44), mat=metal, bevel=0.02)
        k.box(f"clamp_pad{cx}", (0.16, 0.8, 0.05), at=(cx, 0.0, 0.38), mat=dark, bevel=0.01)

    # Chunky plug at the +X end, with two prongs and a grip.
    k.box("plug", (0.32, 0.34, 0.36), at=(1.42, 0.0, 0.37), mat=dark, bevel=0.05)
    k.box("plug_grip", (0.18, 0.38, 0.28), at=(1.29, 0.0, 0.37), mat=purple, bevel=0.04)
    k.box("plug_base", (0.36, 0.36, 0.08), at=(1.42, 0.0, 0.04), mat=dark, bevel=0.02)
    for s in (-1, 1):
        k.cyl(f"prong{s}", 0.035, 0.2, at=(1.68, s * 0.09, 0.37), rot=(0, 90, 0), mat=metal, verts=8)
