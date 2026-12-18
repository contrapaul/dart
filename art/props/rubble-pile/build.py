"""Rubble pile: a heap of broken angular concrete chunks with bent rebar.

Round 2 per REVIEW.md: the chunks are bevelled boxes (0.25 to 0.7 m a side)
turned at seeded random angles, in two concrete shades; the biggest pieces
stack up the middle so the top reaches about 0.9 m; smaller pieces tumble
down the sides, each sunk 0.05 m into what is under it. The base is a low
rock patch in dark concrete, not a pale disc. Four bent rebar sticks and one
leaning slab finish it. Catalogue size 2.5 x 2.0 x 0.9 m, bottom at z 0.
Front is +Y: the rebar bends and the leaning slab face +Y.
"""
import random


def build(k):
    rng = random.Random(7)
    conc = k.mat("conc", k.CONCRETE, "concrete", colour2=k.CONCRETE_D, scale=1.0)
    concd = k.mat("concd", k.CONCRETE_D, "concrete", colour2=k.CONCRETE, scale=1.2)
    rebar = k.mat("rebar", k.STEEL_D, "metal", wear=0.3)

    def rot():
        """Seeded random tilt on all three axes."""
        return (rng.uniform(-25, 25), rng.uniform(-25, 25), rng.uniform(0, 180))

    # Base patch: a low dark-concrete rock, 2.4 x 1.8 x 0.25, bottom at z 0.
    k.rock("base", (2.4, 1.8, 0.25), at=(0, 0, 0.10), mat=concd, seed=4, rough=0.25)

    # Central stack: biggest pieces first, each overlapping the last.
    k.box("big_a", (0.70, 0.70, 0.70), at=(0.00, 0.05, 0.49), rot=rot(), mat=concd, bevel=0.02)
    k.box("big_b", (0.62, 0.62, 0.62), at=(-0.40, -0.25, 0.55), rot=rot(), mat=conc, bevel=0.02)
    k.box("big_c", (0.55, 0.55, 0.55), at=(0.38, 0.30, 0.52), rot=rot(), mat=conc, bevel=0.02)
    k.box("mid_a", (0.45, 0.45, 0.45), at=(-0.12, 0.42, 0.62), rot=rot(), mat=concd, bevel=0.02)
    k.box("mid_b", (0.40, 0.40, 0.40), at=(0.18, -0.42, 0.55), rot=rot(), mat=conc, bevel=0.02)
    # Cap: top of the pile lands near 0.9 m.
    k.box("top", (0.32, 0.32, 0.32), at=(0.02, 0.02, 0.70), rot=rot(), mat=conc, bevel=0.02)

    # Side pieces tumbling to the edges, sunk 0.05 into the base patch (top z 0.25).
    k.box("side_a", (0.40, 0.40, 0.40), at=(0.85, -0.20, 0.40), rot=rot(), mat=concd, bevel=0.02)
    k.box("side_b", (0.35, 0.35, 0.35), at=(-0.90, 0.35, 0.37), rot=rot(), mat=conc, bevel=0.02)
    k.box("side_c", (0.30, 0.30, 0.30), at=(0.55, 0.68, 0.35), rot=rot(), mat=concd, bevel=0.02)
    k.box("side_d", (0.28, 0.28, 0.28), at=(-0.72, -0.62, 0.34), rot=rot(), mat=conc, bevel=0.02)
    k.box("side_e", (0.26, 0.26, 0.26), at=(1.05, 0.30, 0.33), rot=rot(), mat=concd, bevel=0.02)
    k.box("side_f", (0.25, 0.25, 0.25), at=(-1.00, -0.30, 0.32), rot=rot(), mat=conc, bevel=0.02)

    # A couple of lumpy rocks filling gaps between the boxes.
    k.rock("rock1", (0.35, 0.35, 0.32), at=(0.62, 0.55, 0.16), mat=conc, seed=11, rough=0.3)
    k.rock("rock2", (0.30, 0.30, 0.28), at=(-0.55, 0.78, 0.14), mat=concd, seed=17, rough=0.3)
    k.rock("rock3", (0.26, 0.26, 0.24), at=(0.25, -0.80, 0.13), mat=conc, seed=23, rough=0.3)

    # A slab leaning against the pile at the front (+Y), tilted 30 degrees.
    k.box("slab", (1.2, 0.6, 0.12), at=(0.30, 0.62, 0.20), rot=(-30, 0, 12), mat=conc, bevel=0.02)

    # Four bent rebar sticks, 0.6 to 1.0 m each, sticking out at angles.
    k.pipe("rebar1", [(0.05, 0.10, 0.55), (0.30, 0.35, 0.88), (0.58, 0.52, 0.86)], 0.02, mat=rebar)
    k.pipe("rebar2", [(0.35, -0.20, 0.60), (0.65, -0.45, 0.85), (0.98, -0.58, 0.80)], 0.02, mat=rebar)
    k.pipe("rebar3", [(-0.50, 0.15, 0.50), (-0.78, 0.10, 0.78), (-0.98, -0.08, 0.88)], 0.02, mat=rebar)
    k.pipe("rebar4", [(-0.20, 0.45, 0.55), (-0.35, 0.75, 0.75), (-0.10, 0.95, 0.70)], 0.02, mat=rebar)