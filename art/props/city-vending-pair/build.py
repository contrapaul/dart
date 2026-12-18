"""Drink machines: two chunky vending machines (one red, one teal) side by
side with glowing display windows and a drop bay, plus a green recycling bin."""


def build(k):
    red = k.mat("red", k.RED, "painted", wear=0.3)
    teal = k.mat("teal", k.TEAL, "painted", wear=0.3)
    trim = k.mat("trim", k.CREAM, "plastic")
    dark = k.mat("dark", k.INK, "plastic")
    glow = k.mat("glow", k.CORE, "glow", glow=2)
    can_o = k.mat("can_o", k.ORANGE, "plastic")
    can_l = k.mat("can_l", k.LIME, "plastic")
    can_s = k.mat("can_s", k.SKY, "plastic")

    for tag, x, body in (("r", -0.64, red), ("t", 0.24, teal)):
        # Main body, bottom at z 0.
        body_obj = k.box(f"body_{tag}", (0.88, 0.85, 1.9), at=(x, 0, 0.95), mat=body, bevel=0.03)
        # Top cap band and base skirt.
        k.box(f"cap_{tag}", (0.92, 0.87, 0.1), at=(x, 0, 1.85), mat=trim, bevel=0.02)
        k.box(f"skirt_{tag}", (0.92, 0.87, 0.12), at=(x, 0, 0.06), mat=dark, bevel=0.02)
        # Recessed display niche cut into the front (+Y).
        cutter = k.box(f"cut_{tag}", (0.72, 0.2, 0.75), at=(x, 0.36, 1.375))
        k.cut(body_obj, cutter)
        # Glowing panel at the back of the niche.
        k.box(f"glow_{tag}", (0.68, 0.04, 0.71), at=(x, 0.29, 1.375), mat=glow)
        # Drop bay: dark panel near the bottom of the front.
        k.box(f"bay_{tag}", (0.5, 0.04, 0.22), at=(x, 0.43, 0.25), mat=dark, bevel=0.01)
        # Back panel so the rear is not blank.
        k.box(f"back_{tag}", (0.6, 0.03, 1.2), at=(x, -0.435, 0.9), mat=trim, bevel=0.01)
        # Button row under the niche.
        for i, bx in enumerate((-0.15, 0, 0.15)):
            k.box(f"btn_{tag}{i}", (0.07, 0.02, 0.07), at=(x + bx, 0.44, 0.85), mat=dark, bevel=0.008)
        # Coin slot plate and slot, right of the buttons. The slot stands
        # 0.005 proud of the plate so it reads.
        k.box(f"coin_{tag}", (0.14, 0.015, 0.18), at=(x + 0.28, 0.4375, 0.62), mat=trim, bevel=0.008)
        k.box(f"slot_{tag}", (0.02, 0.02, 0.09), at=(x + 0.28, 0.44, 0.64), mat=dark)
        # Two shelves of cans inside the niche.
        for row, sz in enumerate((1.14, 1.44)):
            k.box(f"shelf_{tag}{row}", (0.6, 0.14, 0.03), at=(x, 0.36, sz - 0.015), mat=trim)
            for i, cx in enumerate((-0.22, 0, 0.22)):
                k.cyl(f"can_{tag}{row}{i}", 0.045, 0.11, at=(x + cx, 0.36, sz + 0.055),
                      mat=(can_o, can_l, can_s)[(i + row) % 3], verts=12)

    # Recycling bin beside the machines.
    k.box("bin", (0.38, 0.5, 0.7), at=(0.9, 0.05, 0.35), mat=k.mat("bin", k.ROOF_GREEN, "painted", wear=0.3), bevel=0.03)
    k.box("bin_lid", (0.4, 0.54, 0.08), at=(0.9, 0.05, 0.74), mat=trim, bevel=0.02)
    k.box("bin_band", (0.4, 0.52, 0.05), at=(0.9, 0.05, 0.5), mat=trim, bevel=0.01)
