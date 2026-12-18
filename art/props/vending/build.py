"""Vending machine: a teal street machine with an orange cap, a glowing
window full of coloured snack shapes, a coin panel with buttons, and a
pickup flap over a kick plate. Front is +Y. No text or logos."""


def build(k):
    body = k.mat("body", k.TEAL, "painted")
    trim = k.mat("trim", k.TEAL_D, "painted")
    cap = k.mat("cap", k.ORANGE, "painted")
    dark = k.mat("dark", k.CHARCOAL, "plastic")
    steel = k.mat("steel", k.STEEL_D, "painted")
    glow = k.mat("glow", k.CORE, "glow", glow=2)
    snack_a = k.mat("snack_a", k.ORANGE, "plastic")
    snack_b = k.mat("snack_b", k.PURPLE, "plastic")
    snack_c = k.mat("snack_c", k.LIME, "plastic")

    # Plinth and body: plinth 0..0.10, body 0.10..1.76 (0.72 deep), cap on top.
    k.box("plinth", (0.94, 0.68, 0.10), at=(0, 0, 0.05), mat=steel, bevel=0.02)
    k.box("body", (1.0, 0.72, 1.66), at=(0, 0, 0.93), mat=body, bevel=0.03)
    k.box("cap", (1.02, 0.80, 0.14), at=(0, 0, 1.83), mat=cap, bevel=0.03)

    # Orange trim bands near the top of both sides.
    for s in (-1, 1):
        k.box(f"side_band{s}", (0.03, 0.64, 0.10), at=(s * 0.495, 0, 1.64), mat=cap, bevel=0.01)

    # Window frame: four bars around the opening x -0.42..0.14, z 0.78..1.68.
    k.box("frame_top", (0.72, 0.07, 0.07), at=(-0.14, 0.385, 1.715), mat=trim, bevel=0.01)
    k.box("frame_bot", (0.72, 0.07, 0.07), at=(-0.14, 0.385, 0.745), mat=trim, bevel=0.01)
    k.box("frame_l", (0.07, 0.07, 0.90), at=(-0.455, 0.385, 1.23), mat=trim, bevel=0.01)
    k.box("frame_r", (0.07, 0.07, 0.90), at=(0.175, 0.385, 1.23), mat=trim, bevel=0.01)

    # Glowing back panel inside the frame.
    k.box("window_glow", (0.58, 0.05, 0.92), at=(-0.14, 0.375, 1.23), mat=glow)

    # Rows of snack shapes inside the window: three rows, three columns.
    row_z = (0.88, 1.18, 1.48)
    col_x = (-0.30, -0.14, 0.02)
    mats = (snack_a, snack_b, snack_c)
    i = 0
    for z in row_z:
        for x in col_x:
            m = mats[i % 3]
            if i % 3 == 0:
                k.box(f"snack{i}", (0.11, 0.05, 0.17), at=(x, 0.395, z), mat=m, bevel=0.008)
            elif i % 3 == 1:
                k.sphere(f"snack{i}", 0.055, at=(x, 0.395, z), mat=m, scale=(1, 0.5, 1.2), segments=12)
            else:
                k.cyl(f"snack{i}", 0.045, 0.05, at=(x, 0.395, z), rot=(90, 0, 0), mat=m, verts=12)
            i += 1

    # Coin panel to the right of the window: plate, slot, buttons, card slot.
    k.box("coin_plate", (0.16, 0.05, 0.62), at=(0.30, 0.380, 1.30), mat=steel, bevel=0.01)
    k.box("coin_slot", (0.025, 0.02, 0.11), at=(0.30, 0.410, 1.52), mat=dark)
    k.box("card_slot", (0.10, 0.02, 0.025), at=(0.30, 0.410, 1.10), mat=dark)
    for j, m in enumerate((snack_a, snack_b, snack_c)):
        k.cyl(f"button{j}", 0.022, 0.02, at=(0.255 + j * 0.045, 0.410, 1.30),
              rot=(90, 0, 0), mat=m, verts=12)

    # Pickup flap and kick plate at the bottom front.
    k.box("kick", (0.94, 0.05, 0.14), at=(0, 0.380, 0.17), mat=trim, bevel=0.01)
    k.box("flap", (0.46, 0.06, 0.30), at=(-0.14, 0.390, 0.40), mat=cap, bevel=0.02)
    k.box("flap_handle", (0.20, 0.03, 0.04), at=(-0.14, 0.420, 0.30), mat=dark, bevel=0.01)

    # Back: service panel and vent slats.
    k.box("back_panel", (0.60, 0.03, 0.80), at=(0, -0.375, 0.70), mat=trim, bevel=0.01)
    for j in range(3):
        k.box(f"vent{j}", (0.50, 0.03, 0.05), at=(0, -0.375, 1.30 + j * 0.10), mat=dark)