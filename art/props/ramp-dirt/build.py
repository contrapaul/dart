"""Dirt ramp: a 4 x 6 x 1.5 m slope, 0 at the front (+Y) rising to 1.5 m at the
back (-Y). The wedge body gives the slope; lumpy rocks bedded along both side
edges round the sides out; squashed grass lumps cap the top edge; a few stones
and grass tufts sit on the slope so every side has something to read.
Slope surface: z = (3 - y) / 4, so height at any y is (3 - y) / 4.
"""


def build(k):
    dirt = k.mat("dirt", k.DIRT, "dirt", colour2=k.DIRT_D, bump=1.2)
    stone = k.mat("stone", k.ROCK, "rock", colour2=k.ROCK_D, scale=0.8)
    grass = k.mat("grass", k.GRASS, "grass", colour2=k.GRASS_D, scale=0.8)

    # Body: the wedge, turned so it rises toward -Y (the back).
    k.wedge("body", (4.0, 6.0, 1.5), at=(0, 0, 0.75), rot=(0, 0, 180), mat=dirt, bevel=0.05)

    # Rounded sides: lumps bedded into each side edge, sticking out a little.
    # (y, size z, centre z): bottoms stay above z 0, tops stay under the 1.5 m ridge.
    side_rocks = [(-2.2, 1.0, 0.60), (0.0, 0.65, 0.42), (1.7, 0.4, 0.25)]
    for sx in (-1, 1):
        for i, (y, sz, cz) in enumerate(side_rocks):
            k.rock(f"side{sx}{i}", (0.7, 1.7, sz), at=(sx * 1.75, y, cz),
                   mat=dirt, seed=5 + i + (3 if sx > 0 else 0), rough=0.3, detail=2)

    # Grass cap on the top edge: three squashed lumps along the ridge at y = -3,
    # z = 1.5, draped just over the back so the grass reads from behind too.
    for i, x in enumerate((-1.2, 0.0, 1.2)):
        k.rock(f"grass_cap{i}", (1.5, 1.0, 0.35), at=(x, -2.7, 1.38), mat=grass,
               seed=11 + i * 4, rough=0.3, detail=3, flat_bottom=False)

    # Stones on the slope: small lumps sitting on the surface.
    stones = [(-1.1, -1.0), (0.9, -0.2), (-0.4, 1.2), (1.4, 1.8)]
    for i, (x, y) in enumerate(stones):
        k.rock(f"stone{i}", (0.32, 0.3, 0.22), at=(x, y, (3 - y) / 4 + 0.04),
               mat=stone, seed=21 + i * 3, rough=0.35, detail=2)

    # Grass tufts at the foot of the slope, on the flat ground in front.
    for i, x in enumerate((-1.5, 1.3)):
        k.rock(f"tuft{i}", (0.6, 0.5, 0.3), at=(x, 2.6, 0.14), mat=grass,
               seed=31 + i * 5, rough=0.3, detail=2)
