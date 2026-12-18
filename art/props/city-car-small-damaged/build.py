"""Small car, wrecked: built on the approved city-car-small with k.base.
The roof is dented in, windows are broken, the front left wheel is gone
and the car rests on its dropped axle there, purple foam grows on the
bonnet, and rubble lies under the loose wheel."""


def build(k):
    p = k.base("city-car-small")
    foam = k.mat("foam", k.PURPLE, "foam")
    foam_lime = k.mat("foam_lime", k.LIME, "foam")

    # The front left wheel and hub are gone; the suspension hangs to the ground.
    for name in ("wheel-11", "hub-11"):
        k.drop(p[name])
    k.cyl("axle", 0.055, 0.40, at=(-0.62, 1.05, 0.22), rot=(12, -18, 0), mat="steel", verts=12, bevel=0.01)
    k.box("axle_foot", (0.16, 0.16, 0.06), at=(-0.66, 1.05, 0.03), mat="steel", bevel=0.01)

    # Broken windows: the two left side panes, the back window, and the bent mirror.
    for name in ("win_side-10.38", "win_side-1-0.45", "win_back", "mirror-1"):
        k.drop(p[name])

    # Roof dented in: a rock cutter bites a jagged dish into the roof and cabin top.
    k.cut(p["roof"], k.rock("dent_roof", (1.2, 1.3, 0.8), at=(0.15, -0.1, 1.72), seed=4, rough=0.5, detail=2))
    k.cut(p["cabin"], k.rock("dent_cabin", (1.1, 1.2, 0.7), at=(0.15, -0.1, 1.70), seed=9, rough=0.5, detail=2))
    # A dent on the rear right quarter panel too, so damage reads from every side.
    k.cut(p["body"], k.rock("rear_dent", (0.7, 0.7, 0.45), at=(0.72, -1.25, 0.95), seed=6, rough=0.5, detail=2))

    # Foam growing on the bonnet, with lime bubbles, and a drip onto the ground.
    k.foam_growth("bonnet_foam", (0.9, 0.8, 0.45), at=(0.05, 1.15, 0.96), mat=foam, seed=3, count=6)
    k.foam_growth("bonnet_lime", (0.5, 0.4, 0.3), at=(-0.28, 1.38, 0.98), mat=foam_lime, seed=7, count=3)
    k.foam_growth("drip", (0.6, 0.5, 0.3), at=(-0.65, 0.92, 0.0), mat=foam, seed=8, count=4)

    # Rubble under the loose corner: body chunks and a fallen hubcap.
    k.rubble("rubble", (0.7, 0.6, 0.3), at=(-0.6, 1.05, 0.0), mat="body", seed=2, count=5)
    k.cyl("hub_lost", 0.13, 0.04, at=(-0.62, 1.42, 0.05), rot=(8, 5, 30), mat="cream", verts=12, bevel=0.01)