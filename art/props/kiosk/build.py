"""Snack kiosk: a chunky toy kiosk with a counter opening, striped awning,
rounded roof edge and a blank sign board on top. Front (+Y) faces the player."""


def build(k):
    # --- materials -------------------------------------------------------
    base = k.mat("base", k.CONCRETE, "concrete")
    shell = k.mat("shell", k.TEAL, "painted")
    trim = k.mat("trim", k.CREAM, "plastic")
    accent = k.mat("accent", k.ORANGE, "plastic", wear=0.3)
    awn = k.mat("awning", k.ORANGE, "stripes", colour2=k.CREAM)

    # --- plinth and body -------------------------------------------------
    k.box("base", (2.5, 2.0, 0.12), at=(0, 0, 0.06), mat=base, bevel=0.03)
    body = k.box("body", (2.2, 1.3, 1.86), at=(0, 0, 1.05), mat=shell, bevel=0.02)
    # Serving window: cut a niche through the front wall, z 1.05..1.75.
    cutter = k.box("cutter", (1.5, 0.6, 0.7), at=(0, 0.65, 1.4), mat=shell)
    k.cut(body, cutter)
    # Darker inner panel at the back of the niche.
    k.box("niche", (1.46, 0.05, 0.66), at=(0, 0.375, 1.4), mat=trim, bevel=0.01)
    # Counter shelf, its top flush with the window sill.
    k.box("shelf", (1.7, 0.5, 0.08), at=(0, 0.72, 1.01), mat=trim, bevel=0.02)

    # --- trim band, corner posts ------------------------------------------
    k.box("band", (2.26, 1.36, 0.10), at=(0, 0, 1.93), mat=accent, bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"post{sx}{sy}", (0.14, 0.14, 1.86), at=(sx * 1.05, sy * 0.60, 1.05),
                  mat=trim, bevel=0.02)

    # --- roof with a rounded edge, and the blank sign board ---------------
    k.box("roof", (2.4, 1.5, 0.20), at=(0, 0, 2.08), mat=accent, bevel=0.06)
    for sx in (-1, 1):
        k.box(f"signpost{sx}", (0.14, 0.14, 0.16), at=(sx * 0.65, 0, 2.24), mat=trim, bevel=0.02)
    k.box("signframe", (1.95, 0.16, 0.52), at=(0, 0, 2.54), mat=accent, bevel=0.03)
    k.box("sign", (1.75, 0.10, 0.36), at=(0, 0.06, 2.54), mat=trim, bevel=0.02)

    # --- striped awning over the counter ----------------------------------
    k.wedge("awning", (1.8, 0.35, 0.25), at=(0, 0.825, 1.855), rot=(0, 0, 180), mat=awn)
    k.box("awningbar", (1.84, 0.08, 0.09), at=(0, 0.96, 1.745), mat=accent, bevel=0.02)

    # --- side louvres ------------------------------------------------------
    for sx in (-1, 1):
        for i, z in enumerate((1.25, 1.40, 1.55)):
            k.box(f"louvre{sx}{i}", (0.08, 0.50, 0.07), at=(sx * 1.12, 0, z), mat=accent, bevel=0.01)

    # --- front panel under the counter, back door --------------------------
    k.box("frontpanel", (1.6, 0.06, 0.70), at=(0, 0.66, 0.55), mat=trim, bevel=0.02)
    k.box("backdoor", (0.8, 0.06, 1.60), at=(0, -0.66, 0.95), mat=trim, bevel=0.02)
    k.box("handle", (0.07, 0.07, 0.30), at=(0.28, -0.72, 1.00), mat=accent, bevel=0.02)
