"""Catwalk: a 4.0 x 1.6 m steel walkway with the deck top at 3 m.
Panelled steel deck plate with grip strips, orange railings with teal caps
and bands on both long sides, two pairs of legs on foot plates with X
cross braces (wall-4m family look: steel, orange, teal)."""
import math


def build(k):
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    deck = k.mat("deck", k.STEEL_D, "panel", colour2="#3a4048")
    rail = k.mat("rail", k.ORANGE, "painted", wear=0.4)
    accent = k.mat("accent", k.TEAL, "painted")
    bolt = k.mat("bolt", k.STEEL_L, "metal")

    DECK_TOP = 3.0
    DECK_T = 0.15
    DECK_BOT = DECK_TOP - DECK_T          # 2.85
    LEG_X = 1.7
    LEG_Y = 0.6

    # Deck plate, full catalogue footprint, top at 3 m.
    k.box("deck", (4.0, 1.6, DECK_T), at=(0, 0, DECK_TOP - DECK_T / 2), mat=deck, bevel=0.02)
    # Grip strips on the deck, clear of the toe boards and railing posts.
    for x in (-1.2, -0.4, 0.4, 1.2):
        k.box(f"grip{x:+.1f}", (0.07, 1.44, 0.03), at=(x, 0, DECK_TOP + 0.015),
              mat=steel, bevel=0.005)
    # Edge beams along X and cross beams along Y, tops flush with the deck
    # underside; they overlap the legs in plan so the frame is one solid.
    for s in (-1, 1):
        k.box(f"edgebeam{s}", (4.0, 0.16, 0.22), at=(0, s * 0.7, DECK_BOT - 0.11),
              mat=steel, bevel=0.02)
        k.box(f"crossbeam{s}", (0.16, 1.36, 0.22), at=(s * LEG_X, 0, DECK_BOT - 0.11),
              mat=steel, bevel=0.02)
    # Two pairs of legs on foot plates, from the ground up to the deck.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"foot{sx}{sy}", (0.34, 0.34, 0.1), at=(sx * LEG_X, sy * LEG_Y, 0.05),
                  mat=steel, bevel=0.02)
            k.box(f"leg{sx}{sy}", (0.16, 0.16, DECK_BOT - 0.1),
                  at=(sx * LEG_X, sy * LEG_Y, (DECK_BOT + 0.1) / 2), mat=steel, bevel=0.02)
    # X cross braces in the Y-Z plane of each leg pair, ends inside the legs.
    ang = math.degrees(math.atan2(2 * LEG_Y, 2.1))
    blen = math.hypot(2 * LEG_Y, 2.1)
    for sx in (-1, 1):
        for a in (-1, 1):
            k.box(f"brace{sx}{a}", (0.09, 0.09, blen), at=(sx * LEG_X, 0, 1.45),
                  rot=(a * ang, 0, 0), mat=steel, bevel=0.01)
    # Bolt heads on the front (+Y) faces of the two front legs.
    for sx in (-1, 1):
        for z in (0.5, 2.3):
            k.cyl(f"bolt{sx}{z}", 0.035, 0.06, at=(sx * LEG_X, LEG_Y + 0.11, z),
                  rot=(90, 0, 0), mat=bolt, verts=12)
    # Railings on both long sides: posts, orange top and middle rails with
    # teal ball caps, teal bands, and an orange toe board on the deck edge.
    for s in (-1, 1):
        y = s * 0.7
        for x in (-1.9, 0.0, 1.9):
            k.box(f"post{x:+.1f}{s}", (0.09, 0.09, 0.44), at=(x, y, DECK_TOP + 0.22),
                  mat=steel, bevel=0.01)
            k.box(f"band{x:+.1f}{s}", (0.115, 0.115, 0.06), at=(x, y, DECK_TOP + 0.31),
                  mat=accent, bevel=0.01)
        k.cyl(f"toprail{s}", 0.055, 3.89, at=(0, y, DECK_TOP + 0.445), rot=(0, 90, 0),
              mat=rail, verts=12, bevel=0.005)
        k.cyl(f"midrail{s}", 0.035, 3.89, at=(0, y, DECK_TOP + 0.19), rot=(0, 90, 0),
              mat=rail, verts=8, bevel=0.005)
        for sx in (-1, 1):
            k.sphere(f"topcap{sx}{s}", 0.055, at=(sx * 1.945, y, DECK_TOP + 0.445),
                     mat=accent, segments=6)
        k.box(f"toe{s}", (4.0, 0.06, 0.16), at=(0, s * 0.77, DECK_TOP + 0.08),
              mat=rail, bevel=0.01)
