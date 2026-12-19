"""Factory crate: gunmetal recessed panels, thick frame, lime stripe
band and a small mint lamp on top. Planet-wall-4m look, front at +Y."""


def build(k):
    S = 1.12
    F = 0.11
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    frame = k.mat("frame", k.PL_METAL_D, "painted", wear=0.3)
    band = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    rivet = k.mat("rivet", k.PL_METAL_L, "metal")
    lamp = k.mat("lamp", k.SLUDGE_MINT, "glow", glow=2.5)

    k.box("core", (S - 0.04, S - 0.04, S - 0.04), at=(0, 0, S / 2), mat=panel, bevel=0)
    h = S / 2 - F / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"post{sx}{sy}", (F, F, S), at=(sx * h, sy * h, S / 2), mat=frame, bevel=0.02)
    for z in (F / 2, S - F / 2):
        for s in (-1, 1):
            k.box(f"rx{s}_{z:.2f}", (S, F, F), at=(0, s * h, z), mat=frame, bevel=0)
            k.box(f"ry{s}_{z:.2f}", (F, S, F), at=(s * h, 0, z), mat=frame, bevel=0)
    # Lime hazard stripe band around the crate at mid height.
    z = 0.85
    k.box("stripe_f", (S, 0.06, 0.18), at=(0, S / 2 - 0.03, z), mat=stripe, bevel=0)
    k.box("stripe_b", (S, 0.06, 0.18), at=(0, -(S / 2 - 0.03), z), mat=stripe, bevel=0)
    k.box("stripe_l", (0.06, S, 0.18), at=(-(S / 2 - 0.03), 0, z), mat=stripe, bevel=0)
    k.box("stripe_r", (0.06, S, 0.18), at=(S / 2 - 0.03, 0, z), mat=stripe, bevel=0)
    # Rivets on front and back, above and below the stripe band.
    for y in (-S / 2 - 0.01, S / 2 + 0.01):
        y = y + (0.01 if y > 0 else -0.01)
        for x in (-0.36, 0.0, 0.36):
            for zz in (0.35, 1.0):
                k.cyl(f"rivet{x}_{zz}_{y:+.2f}", 0.04, 0.04, at=(x, y, zz), rot=(90, 0, 0), mat=rivet, verts=8)
    # Purple trim cap on top, then the small mint lamp.
    k.box("cap", (S - 0.02, S - 0.02, 0.05), at=(0, 0, S - 0.025), mat=band, bevel=0)
    k.cyl("lamp_base", 0.14, 0.03, at=(0, 0, S + 0.015), mat=rivet, verts=12, bevel=0)
    k.sphere("lamp", 0.07, at=(0, 0, S + 0.05), mat=lamp, segments=10, scale=(1, 1, 0.6))
