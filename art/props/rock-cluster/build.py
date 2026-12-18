"""Rock cluster: one medium boulder with four small rocks at its foot.

Matches the rock-medium family: merged lumps, rock material with darker
patches, a squashed moss cap sunk into the top of the main lump. The main
lump is ~1.8 x 1.4 x 1.1 m standing on z 0; four small rocks (0.45 to
0.7 m) ring its foot on four different sides, each pushed in so it overlaps
the main rock's foot by 0.05 to 0.1 m, out to the 3.0 x 2.2 x 1.2 m
catalogue box.
"""


def build(k):
    rock = k.mat("rock", k.ROCK, "rock", colour2=k.ROCK_D, bump=1.2, scale=0.6)
    moss = k.mat("moss", k.GRASS_D, "rock", colour2=k.GRASS, bump=1.0, scale=0.6)
    # Main lump: the boulder itself, flat-bottomed, a little wider than
    # rock-medium so the foot rocks can reach the catalogue footprint while
    # still touching it.
    k.rock("main", (1.8, 1.4, 1.12), at=(0, -0.05, 0.49), mat=rock, seed=11, rough=0.3)
    # Four small rocks round the foot, one on each side, each pushed in so it
    # overlaps the main rock's foot by 0.05 to 0.1 m. Different sizes.
    # Left side (-X), the biggest at 0.7 m.
    k.rock("pebble_l", (0.7, 0.58, 0.45), at=(-1.15, 0.3, 0.19), mat=rock, seed=5, rough=0.32)
    # Right side (+X), 0.62 m.
    k.rock("pebble_r", (0.62, 0.52, 0.4), at=(1.18, 0.25, 0.17), mat=rock, seed=19, rough=0.32)
    # Front (+Y), 0.55 m, a little right of centre.
    k.rock("pebble_f", (0.6, 0.55, 0.35), at=(0.1, 0.88, 0.15), mat=rock, seed=23, rough=0.32)
    # Back (-Y), smallest at 0.45 m, a little left of centre.
    k.rock("pebble_b", (0.5, 0.45, 0.3), at=(-0.15, -0.96, 0.13), mat=rock, seed=31, rough=0.32)
    # Moss cap: squashed moss rock sunk into the top of the main lump, toward
    # the back, so only about 0.08 m shows above the stone (as in rock-medium).
    k.rock("moss_cap", (0.55, 0.45, 0.3), at=(-0.15, 0.0, 1.0), mat=moss, seed=3, rough=0.25, flat_bottom=False)
