"""Catwalk platform: a 4 x 4 m grate deck 3 m up on four braced legs.
Rails on +Y, -X and +X, open at -Y for Gantry stairs. A lime lantern on
the +X +Y corner. Deck top at 3.0 m, rail tops at 3.5 m (Claude's review:
solid deck plate, braces from leg to leg, a taller lantern). Planet factory.
"""


def build(k):
    metal = k.mat("metal", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    frame = k.mat("frame", k.PL_METAL_L, "painted", wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "metal")
    purple = k.mat("purple", k.PURPLE, "painted", wear=0.3)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    glow = k.mat("glow", k.SLUDGE, "glow", glow=2.5)
    # Legs and foot pads.
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 1.75, sy * 1.75
            k.box(f"leg{sx}{sy}", (0.14, 0.14, 2.95), at=(x, y, 1.475), mat=metal, bevel=0.03)
            k.box(f"foot{sx}{sy}", (0.34, 0.34, 0.1), at=(x, y, 0.05), mat=dark, bevel=0.03)
            k.box(f"foottrim{sx}{sy}", (0.36, 0.06, 0.04), at=(x, y + 0.15, 0.05), mat=purple, bevel=0.01)
    # One diagonal plus a horizontal bar on each face.
    for sy in (-1, 1):
        k.box(f"braceX{sy}", (3.96, 0.08, 0.12), at=(0, sy * 1.75, 1.925), rot=(0, 27.9 * sy, 0), mat=dark, bevel=0.02)
        k.box(f"barX{sy}", (3.5, 0.07, 0.1), at=(0, sy * 1.75, 1.0), mat=frame, bevel=0.02)
    for sx in (-1, 1):
        k.box(f"braceY{sx}", (0.08, 3.96, 0.12), at=(sx * 1.75, 0, 1.925), rot=(27.9 * sx, 0, 0), mat=dark, bevel=0.02)
        k.box(f"barY{sx}", (0.07, 3.5, 0.1), at=(sx * 1.75, 0, 1.0), mat=frame, bevel=0.02)
    # Deck: a solid plate (nothing to fall through), a perimeter frame and
    # grate bars on top at 0.5 m pitch.
    k.box("deck_plate", (3.72, 3.72, 0.06), at=(0, 0, 2.93), mat=dark)
    for sy in (-1, 1):
        k.box(f"deckrail{ sy}", (4.0, 0.14, 0.12), at=(0, sy * 1.93, 2.95), mat=frame, bevel=0.03)
    for sx in (-1, 1):
        k.box(f"deckrail{sx}", (0.14, 3.72, 0.12), at=(sx * 1.93, 0, 2.95), mat=frame, bevel=0.03)
    for i in range(7):
        p = -1.5 + i * 0.5
        k.box(f"bar_x{i}", (3.72, 0.07, 0.08), at=(0, p, 2.96), mat=metal, bevel=0.02)
        k.box(f"bar_y{i}", (0.07, 3.72, 0.08), at=(p, 0, 2.96), mat=metal, bevel=0.02)
    k.box("deckstripe", (3.72, 0.14, 0.03), at=(0, -1.93, 2.99), mat=stripe, bevel=0.01)
    # Rails on +Y, -X and +X only: posts, mid rail, purple top bar.
    posts = [(x, 1.93) for x in (-1.93, 0, 1.93)] + [(-1.93, y) for y in (-1.0, 0, 1.0)] + [(1.93, y) for y in (-1.0, 0, 1.0)]
    for i, (x, y) in enumerate(posts):
        k.box(f"railpost{i}", (0.09, 0.09, 0.5), at=(x, y, 3.25), mat=frame, bevel=0.02)
    k.box("midY", (4.0, 0.07, 0.07), at=(0, 1.93, 3.3), mat=frame, bevel=0.02)
    k.box("topY", (4.0, 0.08, 0.08), at=(0, 1.93, 3.46), mat=purple, bevel=0.02)
    for sx in (-1, 1):
        k.box(f"midX{sx}", (0.07, 4.0, 0.07), at=(sx * 1.93, 0, 3.3), mat=frame, bevel=0.02)
        k.box(f"topX{sx}", (0.08, 4.0, 0.08), at=(sx * 1.93, 0, 3.46), mat=purple, bevel=0.02)
    # Corner lamp: post, shade and glow head, inset from the +X +Y corner.
    # A lantern box, not a ball, so the post does not read as a figure.
    k.box("lamp_post", (0.12, 0.12, 1.2), at=(1.65, 1.65, 3.6), mat=dark, bevel=0.02)
    k.box("lamp_head", (0.34, 0.34, 0.34), at=(1.65, 1.65, 4.3), mat=glow, bevel=0.04)
    k.box("lamp_cap", (0.44, 0.44, 0.08), at=(1.65, 1.65, 4.5), mat=purple, bevel=0.02)
    k.box("lamp_base", (0.4, 0.4, 0.06), at=(1.65, 1.65, 4.12), mat=purple, bevel=0.02)
