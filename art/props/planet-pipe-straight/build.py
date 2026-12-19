import math


"""Big pipe: a fat gunmetal pipe 1 m across, exactly 4 m long along X,
on two chunky saddle supports with its centre 2 m up. Flanged rings at
both ends and a lime glow band in the middle. Front at +Y."""


def build(k):
    metal = k.mat("metal", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    light = k.mat("light", k.PL_METAL_L, "metal")
    purple = k.mat("purple", k.PURPLE_D, "painted", wear=0.3)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    glow = k.mat("glow", k.SLUDGE, "glow", glow=2.5)
    teal = k.mat("teal", k.TEAL, "painted", wear=0.3)

    # Main pipe along X, hollow at the ends, centre at z 2.0.
    k.cyl("pipe", 0.5, 4.0, at=(0, 0, 2.0), rot=(0, 90, 0), mat=metal, verts=24)
    # Flanged rings at both ends.
    for s in (-1, 1):
        k.tube(f"flange{s}", 0.6, 0.44, 0.16, at=(s * 1.90, 0, 2.0), rot=(0, 90, 0), mat=dark, verts=24)
        k.cyl(f"flange_rim{s}", 0.6, 0.04, at=(s * 1.98, 0, 2.0), rot=(0, 90, 0), mat=light, verts=24)
        for i in range(8):
            a = 2 * math.pi * i / 8
            k.cyl(f"bolt{s}_{i}", 0.04, 0.04, at=(s * 1.98, 0.52 * math.cos(a), 2.0 + 0.52 * math.sin(a)), rot=(0, 90, 0), mat=light, verts=8)
    # Glow band in the middle, teal trim bands either side.
    k.torus("glow_band", 0.52, 0.06, at=(0, 0, 2.0), rot=(0, 90, 0), mat=glow)
    for s in (-1, 1):
        k.torus(f"trim{s}", 0.51, 0.05, at=(s * 0.35, 0, 2.0), rot=(0, 90, 0), mat=teal)
    # Two chunky saddle supports.
    for s in (-1, 1):
        x = s * 1.3
        k.box(f"foot{s}", (0.7, 1.6, 0.3), at=(x, 0, 0.15), mat=rock, bevel=0.05)
        k.box(f"leg{s}", (0.5, 1.0, 1.3), at=(x, 0, 0.95), mat=dark, bevel=0.04)
        k.box(f"stripe{s}", (0.52, 1.02, 0.12), at=(x, 0, 0.45), mat=stripe, bevel=0.02)
        k.box(f"cradle{s}", (0.55, 1.1, 0.15), at=(x, 0, 1.52), mat=light, bevel=0.03)
        k.torus(f"clamp{s}", 0.52, 0.05, at=(x, 0, 2.0), rot=(0, 90, 0), mat=purple)
