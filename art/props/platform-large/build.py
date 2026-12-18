"""Large platform: a 4 x 4 m raised platform 1.5 m high on four chunky
pillars with X cross braces, panelled steel deck, orange fascia band and
teal collars (catwalk family look: steel, orange, teal)."""
import math


def build(k):
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    deck = k.mat("deck", k.STEEL_D, "panel", colour2="#3a4048")
    orange = k.mat("fascia", k.ORANGE, "painted", wear=0.4)
    teal = k.mat("collar", k.TEAL, "painted")
    bolt = k.mat("bolt", k.STEEL_L, "metal")

    H = 1.5                 # catalogue height, deck top at z 1.5
    DECK_T = 0.22           # deck plate thickness
    DECK_BOT = H - DECK_T   # 1.28
    BEAM_BOT = 1.06         # underside of the edge beams
    P = 1.4                 # pillar centre offset in x and y
    PS = 0.55               # pillar section

    # Deck plate, full catalogue footprint, top at 1.5 m.
    k.box("deck", (4.0, 4.0, DECK_T), at=(0, 0, H - DECK_T / 2), mat=deck, bevel=0.02)

    # Orange fascia frame under the deck edge, outer face flush with the
    # 4.0 x 4.0 footprint.
    for s in (-1, 1):
        k.box(f"fasciax{s}", (4.0, 0.16, DECK_BOT - BEAM_BOT),
              at=(0, s * 1.92, (DECK_BOT + BEAM_BOT) / 2), mat=orange, bevel=0.02)
        k.box(f"fasciay{s}", (0.16, 3.68, DECK_BOT - BEAM_BOT),
              at=(s * 1.92, 0, (DECK_BOT + BEAM_BOT) / 2), mat=orange, bevel=0.02)

    # Four chunky pillars on foot plates, from the ground to the deck
    # underside; teal collars ring each pillar under the beams.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"foot{sx}{sy}", (0.75, 0.75, 0.08), at=(sx * P, sy * P, 0.04),
                  mat=steel, bevel=0.02)
            k.box(f"pillar{sx}{sy}", (PS, PS, DECK_BOT - 0.08),
                  at=(sx * P, sy * P, (DECK_BOT + 0.08) / 2), mat=steel, bevel=0.03)
            k.box(f"collar{sx}{sy}", (PS + 0.1, PS + 0.1, 0.12),
                  at=(sx * P, sy * P, 0.98), mat=teal, bevel=0.02)

    # X cross braces on all four sides, ends buried inside the pillars.
    dz = 0.8                      # brace rise, z 0.2 to 1.0
    ang = math.degrees(math.atan2(2 * P, dz))
    blen = math.hypot(2 * P, dz)
    for s in (-1, 1):
        for a in (-1, 1):
            k.box(f"bracex{s}{a}", (0.12, 0.12, blen), at=(0, s * P, 0.6),
                  rot=(0, a * ang, 0), mat=steel, bevel=0.01)
            k.box(f"bracey{s}{a}", (0.12, 0.12, blen), at=(s * P, 0, 0.6),
                  rot=(a * ang, 0, 0), mat=steel, bevel=0.01)

    # Two bolt heads per foot plate and one per pillar face, all vertical
    # or flush so nothing pokes past the catalogue footprint.
    for sx in (-1, 1):
        for sy in (-1, 1):
            for d in (-1, 1):
                k.cyl(f"footbolt{sx}{sy}{d}", 0.04, 0.05,
                      at=(sx * P + d * 0.28, sy * P, 0.1), mat=bolt, verts=12)
            k.cyl(f"pillarbolt{sx}{sy}", 0.045, 0.06,
                  at=(sx * P, sy * (P + PS / 2 - 0.01), 0.55),
                  rot=(90, 0, 0), mat=bolt, verts=12)
