"""Sludge crane: two braced legs, a striped top beam, a trolley and a
round bucket of glowing lime sludge on thick cables. Front at +Y."""


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    light = k.mat("light", k.PL_METAL_L, "metal")
    purple = k.mat("purple", k.PURPLE, "painted", wear=0.2)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    cable = k.mat("cable", k.STEEL_D, "metal")
    sludge = k.mat("sludge", k.SLUDGE, "glow", glow=2.0)
    foam = k.mat("foam", k.LIME, "foam")

    H = 6.2
    # Feet and legs at x = +-2.65, posts at y = +-0.7.
    for sx in (-1, 1):
        k.box(f"foot{sx:+d}", (0.7, 1.8, 0.35), at=(sx * 2.65, 0, 0.175), mat=dark, bevel=0.04)
        for sy in (-1, 1):
            k.box(f"post{sx:+d}_{sy:+d}", (0.32, 0.32, H - 0.35), at=(sx * 2.65, sy * 0.7, (H - 0.35) / 2 + 0.35), mat=panel, bevel=0.03)
            k.cyl(f"footbolt{sx:+d}_{sy:+d}", 0.06, 0.06, at=(sx * 2.65, sy * 0.7, 0.37), mat=light, verts=8)
        # Cross brace between the two posts, as an X in the YZ plane.
        for s in (-1, 1):
            k.box(f"brace{sx:+d}_{s:+d}", (0.12, 4.5, 0.16), at=(sx * 2.65, 0, 3.3), rot=(s * 71.6, 0, 0), mat=dark, bevel=0.02)
    # Beam across the top, with a hazard stripe band under it.
    k.box("beam", (6.0, 1.0, 0.55), at=(0, 0, H + 0.275), mat=panel, bevel=0.04)
    k.box("stripe_band", (6.0, 1.02, 0.28), at=(0, 0, H - 0.14), mat=stripe, bevel=0.02)
    k.box("cap", (6.0, 1.1, 0.18), at=(0, 0, H + 0.64), mat=purple, bevel=0.04)
    # Trolley on the beam at x = 1.2, wheels over the beam.
    for sy in (-1, 1):
        k.cyl(f"wheel{sy:+d}", 0.22, 0.14, at=(1.2, sy * 0.62, H + 0.55), rot=(90, 0, 0), mat=cable, verts=16)
    k.box("trolley", (1.1, 1.0, 0.35), at=(1.2, 0, H - 0.05), mat=purple, bevel=0.04)
    k.box("trolley_trim", (1.14, 0.4, 0.12), at=(1.2, 0, H + 0.14), mat=light, bevel=0.02)
    # Four thick cables from the trolley to the bucket rim.
    for dx in (-0.35, 0.35):
        for dy in (-0.35, 0.35):
            k.cyl(f"cable{dx:+.2f}_{dy:+.2f}", 0.05, 2.6, at=(1.2 + dx, dy, 4.7), mat=cable, verts=10)
    # Round sludge bucket, lathed, with a glowing sludge top.
    k.lathe("bucket", [(0.0, 0.0), (0.55, 0.0), (0.68, 0.25), (0.68, 0.85), (0.6, 1.0), (0.0, 1.0)], at=(1.2, 0, 3.4), mat=panel, verts=24)
    k.cyl("rim", 0.68, 0.1, at=(1.2, 0, 4.35), mat=purple, verts=24, bevel=0.02)
    k.cyl("sludge_top", 0.55, 0.08, at=(1.2, 0, 4.32), mat=sludge, verts=24)
    k.sphere("bubble", 0.14, at=(0.95, 0.2, 4.38), mat=sludge, segments=12)
    k.sphere("bubble2", 0.09, at=(1.45, -0.15, 4.38), mat=sludge, segments=10)
    # Leg top bars, purple bands and front lamps on the beam ends.
    for sx in (-1, 1):
        k.box(f"topbar{sx:+d}", (0.36, 1.72, 0.3), at=(sx * 2.65, 0, 6.05), mat=dark, bevel=0.03)
        k.box(f"band{sx:+d}", (0.4, 1.72, 0.2), at=(sx * 2.65, 0, 1.1), mat=purple, bevel=0.02)
        k.box(f"band2{sx:+d}", (0.4, 1.72, 0.2), at=(sx * 2.65, 0, 5.4), mat=purple, bevel=0.02)
        k.cyl(f"lamp{sx:+d}", 0.13, 0.08, at=(sx * 2.65, 0.56, 6.47), rot=(90, 0, 0), mat=sludge, verts=12)
        for i, x in enumerate((-0.2, 0.0, 0.2)):
            k.cyl(f"rivet{sx:+d}_{i}", 0.05, 0.05, at=(sx * 2.65 + x, 0.92, 0.2), rot=(90, 0, 0), mat=light, verts=8)
    # Beam end caps and a control box on the right leg front.
    for sx in (-1, 1):
        k.box(f"beamcap{sx:+d}", (0.12, 1.06, 0.6), at=(sx * 2.94, 0, 6.47), mat=dark, bevel=0.02)
    k.box("control", (0.45, 0.16, 0.6), at=(2.65, 0.92, 2.2), mat=purple, bevel=0.03)
    k.cyl("control_lamp", 0.06, 0.05, at=(2.65, 1.02, 2.45), rot=(90, 0, 0), mat=sludge, verts=10)
