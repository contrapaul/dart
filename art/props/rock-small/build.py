"""Small rock: two or three smooth merged lumps with a lighter cap on top.

Matches rock-medium's style (merged lumps, rock material with darker patches,
a squashed cap sunk into the top) at toy scale: a main lump, a side lump and
a small low lump, plus a lighter-grey cap so the top reads lighter.
"""


def build(k):
    rock = k.mat("rock", k.ROCK, "rock", colour2=k.ROCK_D, bump=1.2, scale=0.6)
    top = k.mat("top", k.ROCK_L, "rock", colour2=k.ROCK, bump=1.0, scale=0.6)
    # Main lump: the body. Bottom clamped flat, then lifted so z 0 is the ground.
    k.rock("main", (0.56, 0.56, 0.46), at=(0, 0, 0.18), mat=rock, seed=5, rough=0.28, detail=2)
    # Side lump: about 0.3 m across, pushed out on the +X side.
    k.rock("side", (0.34, 0.3, 0.28), at=(0.19, -0.06, 0.12), mat=rock, seed=11, rough=0.28, detail=2)
    # Low lump: small, low, out on the -X/+Y side so every side has shape.
    k.rock("low", (0.26, 0.26, 0.22), at=(-0.2, 0.12, 0.08), mat=rock, seed=23, rough=0.28, detail=2)
    # Lighter top: a squashed rock sunk into the top of the main lump so only
    # a cap shows above the stone.
    k.rock("cap", (0.34, 0.3, 0.22), at=(0.0, 0.0, 0.34), mat=top, seed=3, rough=0.22, detail=2, flat_bottom=False)
