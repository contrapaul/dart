"""Garden wall: a low concrete block wall with a pierced breeze block band
near the top, a rounded cream cap, end posts at the joins and a real hedge
behind it, peeking over the cap and showing through the band openings.
Modular 4 m piece, front at +Y, bottom at z 0. Wall depth y -0.2 to +0.2,
hedge behind from y -0.2 to -0.7."""


def build(k):
    block = k.mat("block", k.CONCRETE, "brick", colour2=k.CONCRETE_L)
    base = k.mat("base", k.CONCRETE_D, "concrete")
    cream = k.mat("cream", k.CREAM, "plastic", wear=0.3)
    leaf = k.mat("leaf", k.GRASS, "grass")

    # Heights: plinth 0 to 0.2, body 0.2 to 0.95, trim strip 0.95 to 1.02,
    # pierced band 1.02 to 1.32, cap 1.32 to 1.47, posts to 1.55 with caps
    # to 1.70, hedge box top at 1.6 with clumps above it.
    k.box("plinth", (4.0, 0.4, 0.2), at=(0, 0, 0.1), mat=base, bevel=0.03)
    k.box("body", (4.0, 0.26, 0.75), at=(0, 0, 0.575), mat=block, bevel=0.02)
    k.box("trim", (4.0, 0.3, 0.07), at=(0, 0, 0.985), mat=cream, bevel=0.015)
    band = k.box("band", (4.0, 0.26, 0.3), at=(0, 0, 1.17), mat=block, bevel=0.02)

    # Eight square breeze block openings, 0.22 x 0.22 m, with cross bars in
    # the block material (a 4 pane look), the hedge showing through. The end
    # posts sit at x +/-1.70 inner faces, so 8 openings use 0.44 m spacing to
    # stay fully visible; cutters are deeper than the band.
    for i in range(8):
        x = -1.54 + i * 0.44
        cutter = k.box(f"hole{i}", (0.22, 0.5, 0.22), at=(x, 0, 1.17))
        k.cut(band, cutter)
        k.box(f"barh{i}", (0.24, 0.26, 0.04), at=(x, 0, 1.17), mat=block, bevel=0.01, segments=1)
        k.box(f"barv{i}", (0.04, 0.26, 0.24), at=(x, 0, 1.17), mat=block, bevel=0.01, segments=1)

    k.box("cap", (4.0, 0.4, 0.15), at=(0, 0, 1.395), mat=cream, bevel=0.055)

    # End posts at x -1.85 and +1.85 so pieces line up with a post at each
    # join, total width stays exactly 4.0 m.
    for j, x in enumerate((-1.85, 1.85)):
        k.box(f"post{j}", (0.3, 0.45, 1.55), at=(x, 0, 0.775), mat=block, bevel=0.02)
        k.box(f"postcap{j}", (0.30, 0.51, 0.15), at=(x, 0, 1.625), mat=cream, bevel=0.05)

    # The hedge: one long box behind the wall, top at 1.6, with six rounded
    # clumps along the top so the silhouette is bumpy.
    k.box("hedge", (3.9, 0.45, 1.2), at=(0, -0.425, 1.0), mat=leaf, bevel=0.1)
    for i, x in enumerate((-1.55, -0.93, -0.31, 0.31, 0.93, 1.55)):
        k.sphere(f"clump{i}", 0.3, at=(x, -0.44, 1.49), mat=leaf, segments=12, scale=(1.4, 0.8, 0.7))
