"""Concrete ramp: solid wedge rising to 1 m at the back, hazard-striped side curbs.

Size 2.0 (x) x 4.0 (y) x ~1.1 (z) m. Front is +Y at height 0; the deck rises
to 1.0 m at the back (-Y). Slope angle a = atan(1/4) = 14.04 deg; the deck
normal is n = (0, sin a, cos a) and the down-slope direction is d = (0, -cos a, sin a).
Parts that lie on the slope are rotated rx = -14.04 deg about X so their local
Z aligns with n, and are sunk a few mm into the deck so nothing floats or
z-fights.
"""
import math

A = math.atan(0.25) * 180 / math.pi          # 14.04 deg slope
SA, CA = math.sin(math.radians(A)), math.cos(math.radians(A))  # 0.2425, 0.9701
RX = (-A, 0, 0)                              # lies a box on the slope


def build(k):
    conc = k.mat("conc", k.CONCRETE, "concrete", colour2=k.CONCRETE_D)
    hazard = k.mat("hazard", k.ORANGE, "stripes", colour2=k.INK)
    steel = k.mat("steel", k.STEEL, "metal", axis="Y", wear=0.3)
    cap = k.mat("cap", k.ORANGE, "painted", wear=0.4)

    # Body: wedge is 0 high at -Y by default; turn it so the high side is the back.
    k.wedge("body", (2.0, 4.0, 1.0), at=(0, 0, 0.5), rot=(0, 0, 180), mat=conc, bevel=0.02)

    # Side curbs, full slope length, bottom sunk 4 mm into the deck.
    # Centre = deck midpoint (0,0,0.5) + 0.066*n (half height 0.07 minus sink 0.004).
    for s in (-1, 1):
        k.box(f"curb{s}", (0.1, 4.05, 0.14),
              at=(s * 0.95, 0.066 * SA, 0.5 + 0.066 * CA), rot=RX, mat=hazard, bevel=0.015)

    # Orange coping along the top back edge, between the curbs, sunk into the deck.
    k.box("cap", (1.82, 0.18, 0.12), at=(0, -1.95, 1.01), mat=cap, bevel=0.02)
    for s in (-1, 1):
        k.cyl(f"capbolt{s}", 0.028, 0.035, at=(s * 0.55, -1.95, 1.0825),
              mat=steel, verts=12, bevel=0.004, segments=1)

    # Steel nose plate where you roll on at the front, sunk 8 mm into the deck.
    # Surface point at t=-1.88 along d from (0,0,0.5): (0, 1.8238, 0.0452).
    k.box("nose", (1.78, 0.26, 0.035), at=(0, 1.8238 + 0.0095 * SA, 0.0452 + 0.0095 * CA),
          rot=RX, mat=steel, bevel=0.008)
    for s in (-1, 1):
        k.cyl(f"nosebolt{s}", 0.02, 0.04,
              at=(s * 0.7, 1.8238 + 0.012 * SA, 0.0452 + 0.012 * CA),
              rot=RX, mat=steel, verts=12, bevel=0.004, segments=1)

    # Three anti-slip ribs across the deck, sunk 8 mm.
    for i, t in enumerate((-0.9, 0.0, 0.9)):
        y, z = -t * CA, 0.5 + t * SA          # surface point at t along d
        k.box(f"rib{i}", (1.78, 0.1, 0.04),
              at=(0, y + 0.012 * SA, z + 0.012 * CA), rot=RX, mat=steel, bevel=0.008)

    # Steel access hatch on the back face, with four bolts.
    k.box("hatch", (1.3, 0.06, 0.62), at=(0, -2.01, 0.45), mat=steel, bevel=0.012)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.cyl(f"hatchbolt{sx}{sz}", 0.03, 0.04, at=(sx * 0.52, -2.05, 0.45 + sz * 0.2),
                  rot=(90, 0, 0), mat=steel, verts=12, bevel=0.004, segments=1)
