"""Rock arch: a natural stone arch you can walk under.

Two stacked-rock legs carry a band of lumps along a semicircular arc.
The group reference is rock-medium: merged lumps, rock kind with darker
patches, moss caps sunk into the tops. A corridor box is boolean-cut out
of every leg and arch lump so the opening is guaranteed clear: at least
3.2 m wide and 3.0 m tall, centred, down to the floor.
"""

import math


def build(k):
    rock = k.mat("rock", k.ROCK, "rock", colour2=k.ROCK_D, bump=1.2, scale=0.6)
    moss = k.mat("moss", k.GRASS_D, "rock", colour2=k.GRASS, bump=1.0, scale=0.6)

    # The guaranteed-clear corridor: 3.2 m wide, 3.0 m tall, centred, floor to ceiling.
    def clear(ob):
        cutter = k.box("cutter", (3.2, 3.6, 3.0), at=(0, 0, 1.5), mat=rock)
        return k.cut(ob, cutter)

    # Legs: three lumps each, stacked, inner faces trimmed to the corridor by clear().
    for s in (-1, 1):
        clear(k.rock(f"leg_base{s}", (1.7, 2.2, 1.3), at=(s * 2.1, 0, 0.55),
                     mat=rock, seed=41 + s, rough=0.28, detail=3))
        clear(k.rock(f"leg_mid{s}", (1.4, 2.0, 1.3), at=(s * 2.2, 0.12, 1.6),
                     mat=rock, seed=45 + s, rough=0.3, detail=3))
        clear(k.rock(f"leg_top{s}", (1.25, 1.7, 1.2), at=(s * 2.1, -0.05, 2.55),
                     mat=rock, seed=49 + s, rough=0.3, detail=3))

    # Arch band: lumps along a semicircular arc, centre (0, 0, 2.0), radius 1.9.
    # Each lump is turned so its long axis follows the arc tangent.
    cz, R = 2.0, 1.9
    for i, adeg in enumerate((20, 43, 67, 90, 113, 137, 160)):
        a = math.radians(adeg)
        clear(k.rock(f"arch{i}", (1.25, 2.2, 1.05),
                     at=(R * math.cos(a), 0, cz + R * math.sin(a)),
                     rot=(0, -(adeg + 90), 0), mat=rock, seed=60 + i, rough=0.3, detail=3))

    # Moss caps: squashed rocks sunk into the crown and the left leg top.
    k.rock("moss_crown", (1.1, 0.9, 0.4), at=(0.1, 0.15, 4.3),
           mat=moss, seed=7, rough=0.25, detail=3, flat_bottom=False)
    k.rock("moss_leg", (0.7, 0.6, 0.3), at=(-2.15, -0.15, 3.05),
           mat=moss, seed=3, rough=0.25, detail=3, flat_bottom=False)

    # Foot rocks at the base of the legs, scattered just outside the corridor.
    for i, (fx, fy) in enumerate(((-2.55, 0.85), (-2.6, -0.8), (2.55, 0.8), (2.6, -0.85))):
        k.rock(f"foot{i}", (0.6, 0.5, 0.45), at=(fx, fy, 0.18),
               mat=rock, seed=70 + i, rough=0.3, detail=1)

    # Accent lumps half-sunk into the front (+Y) and back faces of the legs.
    k.rock("accent_f", (0.7, 0.5, 0.6), at=(-2.0, 0.95, 1.0), mat=rock, seed=81, rough=0.3, detail=1)
    k.rock("accent_b", (0.7, 0.5, 0.6), at=(2.05, -0.95, 1.3), mat=rock, seed=82, rough=0.3, detail=1)
