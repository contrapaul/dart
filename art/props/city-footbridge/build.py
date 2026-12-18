"""Footbridge: a deck 5 m up spanning 8 m between two stair flights, real
steps down at both ends along X, pastel side panels with a teal rail on top,
concrete legs, cream fascia. Front is +Y; symmetric about X and Y."""
import math


def build(k):
    conc = k.mat("conc", k.CONCRETE, "concrete")
    wall = k.mat("wall", k.WALL_SKY, "plastic", wear=0.3)
    teal = k.mat("teal", k.TEAL, "painted")
    cream = k.mat("cream", k.CREAM, "painted")
    orange = k.mat("orange", k.ORANGE, "painted")

    DECK_Z = 5.0            # walking surface height
    W = 2.4                 # deck and stair width (y)
    RISE, N = 5.0 / 17, 17  # 17 steps of 0.294 m
    RUN = 0.235             # tread depth, each stair is 4.0 m long

    # Deck spans x -4..+4; each stair runs from the deck end down and out
    # to x +-8. Steps are solid blocks down to the ground.
    k.box("deck", (8.0, W, 0.3), at=(0, 0, DECK_Z - 0.15), mat=conc, bevel=0.03)
    for s in (-1, 1):
        for i in range(N):
            top = DECK_Z - i * RISE
            x0 = s * (4.0 + i * RUN)
            k.box(f"step{s}_{i}", (RUN + 0.01, W, top), at=(x0 + s * RUN / 2, 0, top / 2), mat=conc)

    # Side panels along the deck and both stairs, at y +-1.26, with a teal
    # rounded rail on top. Stair panels slope with the nosing line.
    for sy in (-1, 1):
        k.box(f"span{sy}", (8.0, 0.12, 1.0), at=(0, sy * 1.26, 5.5), mat=wall, bevel=0.02)
        k.cyl(f"rail{sy}", 0.07, 8.0, at=(0, sy * 1.26, 6.07), rot=(0, 90, 0), mat=teal, verts=12)
    top_end = DECK_Z - (N - 1) * RISE + 1.0  # panel top at the foot of a stair
    ang = math.degrees(math.atan2(DECK_Z + 1.0 - top_end, 4.0))
    ln = math.hypot(4.0, DECK_Z + 1.0 - top_end)
    for s in (-1, 1):
        for sy in (-1, 1):
            pts = [(s * 4.0, 6.0), (s * 8.0, top_end), (s * 8.0, 0.0), (s * 4.0, 0.0)]
            k.prism(f"spanel{s}{sy}", pts, 0.12, at=(0, sy * 1.26, 0), mat=wall, bevel=0.02)
            k.cyl(f"srail{s}{sy}", 0.07, ln, at=(s * 6.0, sy * 1.26, (6.0 + top_end) / 2),
                  rot=(0, 90 + s * ang if s > 0 else -90 - ang, 0), mat=teal, verts=12)

    # Concrete legs under the deck, on footings.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"leg{sx}{sy}", (0.6, 0.6, 4.7), at=(sx * 3.6, sy * 0.9, 2.35), mat=conc, bevel=0.03)
            k.box(f"foot{sx}{sy}", (0.9, 0.9, 0.2), at=(sx * 3.6, sy * 0.9, 0.1), mat=conc, bevel=0.02)

    # Cream fascia band along both deck edges.
    for sy in (-1, 1):
        k.box(f"fascia{sy}", (8.0, 0.06, 0.34), at=(0, sy * 1.23, 4.85), mat=cream, bevel=0.01)

    # Orange caps on the rail ends at the foot of each stair, teal bolts on
    # the leg faces, for detail.
    for s in (-1, 1):
        for sy in (-1, 1):
            k.sphere(f"cap{s}{sy}", 0.09, at=(s * 8.0, sy * 1.26, top_end), mat=orange, segments=10)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in (1.4, 3.4):
                k.cyl(f"bolt{sx}{sy}{z}", 0.06, 0.08, at=(sx * 3.6, sy * 1.22, z),
                      rot=(90, 0, 0), mat=teal, verts=12)
