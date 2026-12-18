"""Cliff chunk: one rock mass with three strata ledges, a flat back, moss caps."""


def build(k):
    rock1 = k.mat("rock1", k.ROCK, "rock", colour2=k.ROCK_D, scale=0.8)
    rock2 = k.mat("rock2", k.ROCK_L, "rock", colour2=k.ROCK)
    moss = k.mat("moss", k.GRASS_D, "grass")

    # One mass: the cliff body, bottom flat-clamped then lifted to sit near z 0.
    main = k.rock("main", (4.2, 2.6, 3.8), at=(0, 0, 1.7), mat=rock1, seed=3, rough=0.25, detail=4)

    # Three ledges poking out of the mass all round, which makes the strata.
    ledges = []
    for n, z in enumerate((0.9, 1.9, 2.8)):
        ledges.append(k.rock(f"ledge{n}", (4.4, 2.2, 0.35), at=(0, 0.2, z),
                             mat=rock2, seed=10 + n, rough=0.15))

    # Flat back: cut everything at y -0.95 so the chunk sits against a wall.
    # A new cutter box for each cut, because cut deletes its cutter.
    for part in [main] + ledges:
        k.cut(part, k.box("cut", (7, 2, 7), at=(0, -1.95, 1.75), mat=part.data.materials[0]))

    # Two moss caps sunk into the tops of the upper ledges at the front,
    # only about 0.08 m showing above the rock.
    k.rock("moss0", (0.9, 0.6, 0.25), at=(-0.7, 0.8, 2.03), mat=moss, seed=17, rough=0.3)
    k.rock("moss1", (0.9, 0.6, 0.25), at=(0.8, 0.8, 2.93), mat=moss, seed=23, rough=0.3)

    # Four foot rocks at the front, touching the base. Bottom clamp puts a
    # rock's flat bottom at at.z - 0.38 * size, so at.z = 0.38 * s lands on z 0.
    feet = [(-1.3, 1.15, 0.55), (-0.3, 1.25, 0.35), (0.7, 1.10, 0.60), (1.5, 1.20, 0.30)]
    for i, (x, y, s) in enumerate(feet):
        k.rock(f"foot{i}", (s, s * 0.8, s), at=(x, y, s * 0.38), mat=rock1, seed=30 + i, rough=0.25)