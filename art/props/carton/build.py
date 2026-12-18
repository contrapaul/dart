"""Cardboard box: a carton with taped-shut flaps, a tape strip across the top
and blank label panels. Front is +Y."""


def build(k):
    card = k.mat("card", k.SAND, "plastic", wear=0.3)
    card_d = k.mat("card_d", k.WOOD, "plastic", wear=0.4)
    cream = k.mat("cream", k.CREAM, "plastic")

    # Body: 0.6 x 0.45 x 0.40, bottom at z 0.
    k.box("body", (0.6, 0.45, 0.40), at=(0, 0, 0.20), mat=card, bevel=0.012)

    # Darker printed band round the bottom.
    k.box("band", (0.606, 0.456, 0.05), at=(0, 0, 0.045), mat=card_d, bevel=0.005)

    # Two top flaps meeting at a seam across the middle (y 0).
    for s in (-1, 1):
        k.box(f"flap{s}", (0.598, 0.221, 0.03), at=(0, s * 0.1125, 0.415),
              mat=card, bevel=0.006)
    # Dark seam strip filling the gap between the flaps.
    k.box("seam", (0.59, 0.004, 0.026), at=(0, 0, 0.4155), mat=card_d)

    # Tape strip across the top, over the seam, flush with the sides.
    k.box("tape", (0.09, 0.45, 0.008), at=(0, 0, 0.434), mat=cream)
    # Tape tabs hanging a little over the front and back edges.
    for s in (-1, 1):
        k.box(f"tape_tab{s}", (0.09, 0.008, 0.08), at=(0, s * 0.226, 0.398), mat=cream)

    # Blank label panels: one on the front (+Y), one on the right side (+X).
    k.box("label_front", (0.22, 0.006, 0.15), at=(0, 0.226, 0.22), mat=cream, bevel=0.003)
    k.box("label_side", (0.006, 0.14, 0.10), at=(0.303, 0, 0.25), mat=cream, bevel=0.003)
