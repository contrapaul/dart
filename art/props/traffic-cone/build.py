"""Traffic cone: an orange cone on a square base, two cream bands, toy look."""


def build(k):
    base = k.mat("cone-base", k.ORANGE_D, "plastic", wear=0.4)
    body = k.mat("cone-body", k.ORANGE, "plastic")
    band = k.mat("cone-band", k.CREAM, "plastic", wear=0.2)

    # Square base slab, 0.45 x 0.45 x 0.06.
    k.box("base", (0.45, 0.45, 0.06), at=(0, 0, 0.03), mat=base, bevel=0.02)
    # Collar where the cone meets the base.
    k.cyl("collar", 0.20, 0.09, at=(0, 0, 0.085), mat=base, verts=16, bevel=0.01)
    # Cone body: r 0.175 at z 0.06 down to r 0.02 at z 0.725.
    # radius(z) = 0.175 - 0.2331 * (z - 0.06)
    k.cyl("cone", 0.175, 0.665, at=(0, 0, 0.3925), r2=0.02, mat=body, verts=16)
    # Two cream bands, following the cone slope and standing a little proud.
    # Band 1: z 0.32..0.39, radii 0.126 -> 0.110.
    k.cyl("band1", 0.126, 0.07, at=(0, 0, 0.355), r2=0.110, mat=band, verts=16)
    # Band 2: z 0.48..0.55, radii 0.089 -> 0.073.
    k.cyl("band2", 0.089, 0.07, at=(0, 0, 0.515), r2=0.073, mat=band, verts=16)
    # Rounded tip cap, top at z 0.75.
    k.sphere("cap", 0.028, at=(0, 0, 0.722), mat=body, segments=8)
