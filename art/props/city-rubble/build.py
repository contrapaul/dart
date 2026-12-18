"""Rubble pile: a heap of broken concrete with pastel render on the wall
pieces, a bent rail, roof tiles, and purple foam spilling over the front."""


def build(k):
    conc = k.mat("conc", k.CONCRETE, "concrete")
    render = k.mat("render", k.WALL_MINT, "plastic", wear=0.3)
    roof = k.mat("roof", k.ROOF_TERRA, "rooftile", axis="X")
    rail = k.mat("rail", k.TEAL, "painted", wear=0.3)
    foam = k.mat("foam", k.PURPLE, "foam")
    foam_lime = k.mat("foam_lime", k.LIME, "foam")

    # Two layers of broken chunks make the heap.
    k.rubble("heap", (3.9, 3.4, 0.75), at=(0, 0, 0.0), mat="conc", seed=2, count=10)
    k.rubble("heap_top", (2.6, 2.2, 0.7), at=(0.2, -0.2, 0.45), mat="conc", seed=5, count=6)
    k.rubble("heap_back", (2.4, 0.9, 0.55), at=(0.2, -1.0, 0.25), mat="conc", seed=9, count=4)

    # Wall pieces: concrete slabs with a pastel render face left on them.
    k.box("slab_a", (1.7, 0.16, 1.25), at=(-1.15, 0.5, 0.75), rot=(12, 0, 22), mat="conc", bevel=0.02)
    k.box("slab_a_r", (1.6, 0.06, 1.15), at=(-1.15, 0.6, 0.77), rot=(12, 0, 22), mat="render", bevel=0.01)
    k.box("slab_b", (1.3, 0.16, 0.9), at=(1.2, -0.6, 0.62), rot=(-8, 10, -40), mat="conc", bevel=0.02)
    k.box("slab_b_r", (1.2, 0.06, 0.8), at=(1.28, -0.5, 0.63), rot=(-8, 10, -40), mat="render", bevel=0.01)
    k.box("slab_c", (0.9, 0.14, 0.6), at=(0.3, 1.1, 0.45), rot=(30, 0, 60), mat="conc", bevel=0.02)

    # A bent rail stuck into the heap.
    k.pipe("rail", [(0.0, -0.9, 0.45), (0.7, -1.2, 0.8), (1.3, -0.7, 0.55)], r=0.05, mat="rail")

    # Roof tiles scattered over the front.
    for i, (x, y, r) in enumerate(((-0.7, 1.4, 15), (0.5, 1.3, -30), (1.5, 0.9, 55))):
        k.box(f"tile{i}", (0.55, 0.4, 0.06), at=(x, y, 0.34), rot=(14, -8, r), mat="roof", bevel=0.02)

    # Purple foam spilling over the front, a few lime bubbles in it.
    k.foam_growth("foam", (2.4, 1.8, 0.9), at=(0.4, 0.9, 0.45), mat="foam", seed=3, count=6)
    k.foam_growth("lime", (1.2, 1.0, 0.6), at=(-1.0, 1.1, 0.3), mat="foam_lime", seed=7, count=3)
