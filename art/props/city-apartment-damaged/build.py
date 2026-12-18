"""Apartment block, damaged: built on the approved city-apartment with k.base.

A big bite is taken out of the top front right corner (the end away from the
stair tower), through the top two floors, so the floor bands, walkways,
parapets and roof railing are broken and the slabs show. Purple foam fills
the bite and spills down the front to a pool, the rooftop tank is toppled,
and a rubble heap with a leaning walkway slab lies at the base. The back has
two broken windows and a hanging balcony rail.
"""


def build(k):
    p = k.base("city-apartment")
    foam = k.mat("foam", k.PURPLE, "foam")
    foam_lime = k.mat("foam_lime", k.LIME, "foam")

    # A big bite out of the top front right corner, through the top two floors.
    bites = [
        ("walls", (5.0, 4.5, 6.4), (5.8, 3.6, 9.1), 4),
        ("band3", (5.0, 4.5, 1.4), (5.8, 3.6, 9.0), 5),
        ("band2", (5.0, 4.5, 1.4), (5.8, 3.6, 6.0), 6),
        ("fascia", (5.0, 4.5, 1.4), (5.8, 3.6, 11.95), 7),
        ("deck", (5.0, 4.5, 1.4), (5.8, 3.3, 12.1), 8),
        ("walk3", (5.0, 3.4, 1.2), (5.8, 4.2, 8.91), 9),
        ("walk2", (5.0, 3.4, 1.2), (5.8, 4.2, 5.91), 10),
        ("par3", (5.0, 1.4, 1.6), (5.8, 5.03, 9.5), 11),
        ("par2", (5.0, 1.4, 1.6), (5.8, 5.03, 6.5), 12),
        ("parc3", (5.0, 1.6, 1.0), (5.8, 5.03, 9.97), 13),
        ("parc2", (5.0, 1.6, 1.0), (5.8, 5.03, 6.97), 14),
        ("rp_f", (5.0, 1.4, 1.4), (5.8, 3.22, 12.4), 15),
        ("rpc_f", (5.0, 1.6, 1.0), (5.8, 3.22, 12.65), 16),
        ("rp_r", (1.4, 4.5, 1.4), (6.42, 3.0, 12.4), 17),
        ("rpc_r", (1.6, 4.5, 1.0), (6.42, 3.0, 12.65), 18),
    ]
    for name, size, at, seed in bites:
        k.cut(p[name], k.rock(f"bite_{name}", size, at=at, seed=seed, rough=0.4, detail=2))

    # Parts knocked away in the bite: corner column, downpipe, roof rail posts,
    # the front rail pipes (one is rehung bent below), doors and windows inside.
    gone = ("col4", "pipe_fr.0", "rpf4", "rpf5", "rpr3", "rpr4",
            "rrf12.98.0", "rrf13.28.0", "rrr12.98.0", "rrr13.28.0",
            "tank", "tankc", "tankl0", "tankl1", "tankl2", "tankl3",
            "fd22fr", "fd22lf", "fd22hd", "fd32fr", "fd32lf", "fd32hd")
    for name in list(p):
        if name in gone or name.split(".")[0] in gone:
            k.drop(p[name])

    # The roof rail, bent down into the bite. No joint balls: they cost 224
    # tris each and the bends are shallow, so the runs meet cleanly.
    k.pipe("rr_bend", [(2.6, 3.22, 12.98), (4.2, 3.24, 12.9), (5.2, 3.3, 12.1)],
           0.045, mat="trim", verts=8, joints=False)

    # The tank, toppled on its side on the deck near the bite.
    k.lathe("tank_topped", [(0, 0), (0.72, 0), (0.72, 0.6), (0.52, 0.78), (0, 0.84)],
            at=(3.4, 1.4, 12.87), rot=(0, 90, 30), mat="unit", verts=12)

    # Foam: a mass filling the bite, a tongue spilling down the front over the
    # walkways to the ground, a pool at the base, and a few lime bubbles.
    # Counts are trimmed from the review numbers to stay under the 20000 tri
    # budget: each foam bubble costs 224 tris, so 32 would not fit.
    k.foam_growth("growth", (4.6, 4.0, 5.0), at=(5.0, 3.4, 6.8), mat=foam, seed=3, count=12)
    k.foam_growth("drip", (2.4, 2.0, 9.0), at=(5.2, 4.3, 0.4), mat=foam, seed=33, count=6)
    k.foam_growth("pool", (4.5, 2.6, 1.2), at=(4.8, 4.2, 0.0), mat=foam, seed=9, count=2)
    k.foam_growth("lime", (1.6, 1.4, 1.4), at=(3.8, 3.6, 10.2), mat=foam_lime, seed=11, count=1)

    # A big rubble heap under the corner, in the wall and base materials,
    # with a broken walkway slab leaning in it.
    k.rubble("rubble", (4.6, 2.8, 1.2), at=(4.9, 4.2, 0.0), mat="wall", seed=2, count=8)
    k.rubble("rubble_c", (2.4, 1.8, 0.7), at=(5.9, 4.4, 0.0), mat="base", seed=5, count=4)
    k.box("slab", (2.4, 1.5, 0.16), at=(4.3, 4.7, 0.68), rot=(58, 0, -20), mat="base", bevel=0.02)

    # The back: two windows broken open and one balcony rail hanging down.
    for name in ("bw1fr", "bw1gl", "bw3fr", "bw3gl", "rail32.0"):
        k.drop(p[name])
    k.pipe("rail_hang", [(4.3, -4.54, 10.95), (3.2, -4.62, 10.2), (2.4, -4.64, 9.7)],
           0.045, mat="unit", verts=8, joints=False)
