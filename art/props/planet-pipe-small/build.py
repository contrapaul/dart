"""Small pipe run: three pipes along X at 0.8 m on two stands.

Planet decor, gunmetal pipes on plum rock feet with purple, teal and
lime bands. Exactly 4.0 m long so runs join end to end.
"""

L, Z, R = 4.0, 0.8, 0.075


def build(k):
    pipe = k.mat("pipe", k.PL_METAL, "painted", wear=0.3)
    stand = k.mat("stand", k.PL_METAL_D, "painted", wear=0.3)
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    trim = k.mat("trim", k.PL_METAL_L, "metal")
    colours = [k.PURPLE, k.TEAL, k.LIME]
    band_mats = [k.mat(f"band{i}", c, "painted", wear=0.2) for i, c in enumerate(colours)]

    for i, y in enumerate((-0.2, 0.0, 0.2)):
        k.cyl(f"pipe{i}", R, L, at=(0, y, Z), rot=(0, 90, 0), mat=pipe, verts=10)
        for x in (-1.9, 1.9):
            k.cyl(f"band{i}_{x:+.1f}", 0.086, 0.12, at=(x, y, Z), rot=(0, 90, 0), mat=band_mats[i], verts=12, bevel=0.01, segments=1)
        for sx in (-1, 1):
            k.cyl(f"flange{i}_{sx}", 0.11, 0.05, at=(sx * 1.975, y, Z), rot=(0, 90, 0), mat=trim, verts=12, bevel=0.01, segments=1)

    for sx in (-1, 1):
        x = sx * 1.55
        k.box(f"foot{sx:+.0f}", (0.34, 0.58, 0.1), at=(x, 0, 0.05), mat=rock, bevel=0.04, segments=1)
        for y in (-0.24, 0.24):
            k.box(f"post{sx:+.0f}_{y:+.2f}", (0.13, 0.13, 1.1), at=(x, y, 0.55), mat=stand, bevel=0.03, segments=1)
        k.box(f"topbar{sx:+.0f}", (0.15, 0.62, 0.1), at=(x, 0, 1.1), mat=stand, bevel=0.03, segments=1)
        for y in (-0.2, 0.0, 0.2):
            k.box(f"saddle{sx:+.0f}_{y:+.1f}", (0.13, 0.15, 0.07), at=(x, y, 0.705), mat=trim, bevel=0.015, segments=1)
