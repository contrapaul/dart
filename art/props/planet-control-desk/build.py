"""Planet control desk: gunmetal sloped console, glowing screens, buttons."""


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    metal = k.mat("metal", k.PL_METAL_D, "painted", wear=0.3)
    trim = k.mat("trim", k.PL_METAL_L, "metal")
    band = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    screen_lime = k.mat("scr_lime", k.SLUDGE, "glow", glow=2.0)
    screen_mint = k.mat("scr_mint", k.SLUDGE_MINT, "glow", glow=2.0)

    # Plinth, pedestal and front panel.
    k.box("plinth", (2.5, 1.2, 0.18), at=(0, 0, 0.09), mat=metal, bevel=0.04)
    k.box("pedestal", (1.8, 0.9, 0.85), at=(0, -0.05, 0.60), mat=panel, bevel=0.04)
    k.box("front", (2.3, 0.12, 0.55), at=(0, 0.52, 0.55), mat=band, bevel=0.03)
    k.box("stripe", (2.3, 0.13, 0.14), at=(0, 0.52, 0.30), mat=stripe, bevel=0.02)
    # Sloped desk top, high at the back (-Y).
    k.box("top", (2.5, 1.05, 0.10), at=(0, 0, 1.20), rot=(-20, 0, 0), mat=panel, bevel=0.04)
    # Back riser with a lamp.
    k.box("riser", (2.5, 0.18, 0.34), at=(0, -0.51, 1.40), mat=band, bevel=0.03)
    k.cyl("lamp_ring", 0.14, 0.08, at=(-1.0, -0.42, 1.40), rot=(90, 0, 0), mat=trim, verts=12)
    k.sphere("lamp", 0.10, at=(-1.0, -0.42, 1.40), mat=screen_mint, segments=12, scale=(1, 0.5, 1))
    # Two glowing screens on the slope, with bar shapes on each.
    for name, mat, x in (("scr1", screen_lime, -0.62), ("scr2", screen_mint, 0.62)):
        k.box(name, (0.95, 0.06, 0.42), at=(x, -0.25, 1.38), rot=(-20, 0, 0), mat=mat, bevel=0.02)
        for i, h in enumerate((0.12, 0.20, 0.08)):
            k.box(f"{name}_bar{i}", (0.18, 0.03, h), at=(x - 0.28 + i * 0.28, -0.25, 1.30 + h / 2), rot=(-20, 0, 0), mat=trim, bevel=0.01)
    # Buttons and levers on the front of the slope.
    purp = k.mat("purp", k.PURPLE, "plastic")
    teal = k.mat("teal", k.TEAL, "plastic")
    for i, (bx, bm) in enumerate(((-0.9, purp), (-0.6, teal), (-0.3, purp), (0.3, teal), (0.6, purp), (0.9, teal))):
        k.cyl(f"btn{i}", 0.07, 0.07, at=(bx, 0.28, 1.16), rot=(70, 0, 0), mat=bm, verts=12, bevel=0.01)
    for lx in (-0.15, 0.15):
        k.cyl(f"lever_{lx}", 0.045, 0.22, at=(lx, 0.28, 1.24), rot=(15, 0, 0), mat=trim, verts=10)
        k.sphere(f"knob_{lx}", 0.08, at=(lx, 0.32, 1.36), mat=purp, segments=12)
    # Side trim, rear vent and feet.
    for sx in (-1, 1):
        k.box(f"side{sx}", (0.08, 0.8, 0.7), at=(sx * 1.20, -0.05, 0.60), mat=band, bevel=0.03)
        k.box(f"foot{sx}", (0.24, 0.24, 0.12), at=(sx * 1.05, 0.35, 0.06), mat=metal, bevel=0.03)
    k.box("vent", (1.2, 0.06, 0.5), at=(0, -0.52, 0.55), mat=metal, bevel=0.02)
    for i in range(4):
        k.box(f"vent_bar{i}", (1.1, 0.05, 0.05), at=(0, -0.55, 0.38 + i * 0.12), mat=trim)
