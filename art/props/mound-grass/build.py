"""Grass mound: a low walkable hill 6 x 6 x 1.2 m, grass on top fading to dirt.

The body is a lathed dirt dome following a cubic Hermite profile, rounded at
the apex and at 21.8 degrees at the rim: its steepest point is about 27.5
degrees, under the 30 degree walk-over limit. A shallow grass dome is sunk
into the top (the moss-cap trick from rock-medium): its crown is the 1.2 m
top, grass shows out to about r 2.2 m and the dirt reads at the edges.
Three pebbles and two grass tufts sit at the foot and along the grass line
for detail.
"""
import math


def build(k):
    R = 3.0
    dirt = k.mat("dirt", k.DIRT, "dirt", colour2=k.DIRT_D, scale=0.5, bump=1.2)
    grass = k.mat("grass", k.GRASS, "grass", colour2=k.GRASS_D, scale=0.5, bump=1.0)
    stone = k.mat("stone", k.ROCK, "rock", colour2=k.ROCK_D, bump=1.2, scale=0.6)

    # Dirt body: h(t) = HD * (t^3 - 2t^2 + 1), t = r/R, apex a little under
    # the grass crown so the two never fight at the top. Rim slope 0.4
    # (21.8 deg), max slope 0.52 (27.5 deg) at t = 2/3.
    HD = 1.17
    prof = [(0.0, HD)]
    for i in range(1, 17):
        t = i / 16
        prof.append((R * t, HD * (t ** 3 - 2 * t * t + 1)))
    prof.append((0.0, 0.0))  # close the bottom
    k.lathe("dirt_hill", prof, mat=dirt, verts=24)

    # Grass cap: crown at 1.20 (the catalogue height), following a gentle
    # z = 1.20 - 0.17 r^2 curve so it stays above the dirt out to r 2.2, where
    # the two surfaces meet in a soft seam; beyond that the cap dives under
    # the dirt and only the grass top shows.
    gprof = [(0.0, 1.20), (0.6, 1.14), (1.2, 0.96), (1.7, 0.71),
             (2.0, 0.52), (2.18, 0.39), (2.3, 0.30), (2.4, 0.12), (0.0, 0.05)]
    k.lathe("grass_cap", gprof, mat=grass, verts=24)

    # Pebbles half-sunk on the lower slope.
    for i, (a, s) in enumerate(((80, 0.55), (160, 0.48), (300, 0.6))):
        x, y = 2.62 * math.cos(math.radians(a)), 2.62 * math.sin(math.radians(a))
        k.rock(f"pebble{i}", (s, s * 0.85, 0.3), at=(x, y, 0.16),
               mat=stone, seed=5 + i * 7, rough=0.25, detail=2)

    # Grass tufts straddling the grass line.
    for i, a in enumerate((30, 200)):
        x, y = 2.3 * math.cos(math.radians(a)), 2.3 * math.sin(math.radians(a))
        k.rock(f"tuft{i}", (0.5, 0.45, 0.22), at=(x, y, 0.3),
               mat=grass, seed=11 + i * 9, rough=0.25, detail=2)
