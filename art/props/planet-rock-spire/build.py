"""Rock column: a tall rock formation for the Planet ground group, 2 x 2 x 6 m.
Four upright rock pillars of different heights fused into one mass, each
with its tip sliced off blunt and slightly tilted, so it reads as rock and never as a stack of stones or a
figure. Glowing bubble clusters round the foot. Written by Claude after
three Glimmer rounds (PLANET-01).
"""


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    dark = k.mat("dark", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    lime = k.mat("lime", k.SLUDGE, "glow", glow=2)
    mint = k.mat("mint", k.SLUDGE_MINT, "glow", glow=1.5)

    # Upright pillars (tall, narrow rocks), the tallest at the back right.
    for i, (x, y, w, h, m, s) in enumerate((
            (0.25, -0.2, 1.05, 6.0, rock, 3),
            (-0.35, -0.25, 0.95, 4.6, dark, 5),
            (0.3, 0.4, 0.9, 3.6, rock, 8),
            (-0.3, 0.35, 0.85, 2.6, dark, 11))):
        pillar = k.rock(f"pillar{i}", (w, w * 0.95, h + 0.8), at=(x, y, (h + 0.8) / 2), mat=m, seed=s, rough=0.18)
        # The tip is sliced off flat and blunt: no point, no round head.
        k.cut(pillar, k.box(f"slice{i}", (2.0, 2.0, 2.0), at=(x, y, h + 1.0), rot=(6 - 4 * i, 5, 0)))
    # A low skirt of rock round the foot, tying the pillars together.
    k.rock("skirt", (2.0, 1.9, 0.9), at=(0, 0, 0.35), mat=rock, seed=17, rough=0.25)
    # Glowing bubbles against the foot, outside the rock.
    k.foam_growth("bubbles_a", (0.8, 0.5, 0.5), at=(0.4, 0.85, 0), mat=lime, seed=2, count=6)
    k.foam_growth("bubbles_b", (0.6, 0.6, 0.45), at=(-0.85, -0.5, 0), mat=mint, seed=5, count=5)
    k.foam_growth("bubbles_c", (0.5, 0.7, 0.4), at=(0.85, -0.6, 0), mat=lime, seed=9, count=4)
