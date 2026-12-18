"""Zebra crossing: an 8 by 4 m road piece. The road runs along Y (as city-road), so the
bars run along Y too, spaced across the road's width in X."""


def build(k):
    asphalt = k.mat("asphalt", k.ASPHALT, "concrete", scale=0.6)
    cream = k.mat("cream", k.CREAM, "plastic")
    # The slab, 0.19 m so the paint sits on top and the whole piece is 0.20 m.
    k.box("slab", (8, 4, 0.19), at=(0, 0, 0.095), mat=asphalt, bevel=0.02)
    # Seven bars 0.45 m wide and 3 m long, 1 m apart across the road.
    for i in range(7):
        k.box(f"stripe{i}", (0.45, 3.0, 0.03), at=(-3.0 + i * 1.0, 0, 0.185), mat=cream)
    # Solid edge lines near both sides, as on city-road.
    for s in (-1, 1):
        k.box(f"edge{s}", (0.12, 3.6, 0.03), at=(s * 3.6, 0, 0.185), mat=cream)
    # Rows of road studs (cat's eyes) flanking the crossing, flush with the paint.
    for s in (-1, 1):
        for i, x in enumerate(range(-3, 4)):
            k.cyl(f"stud{s}{i}", 0.05, 0.03, at=(x, s * 1.85, 0.185), mat=cream, verts=10)
