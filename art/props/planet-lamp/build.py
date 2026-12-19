"""Factory lamp post: a chunky industrial lamp on the Foamer planet.

A square plum rock foot, a gunmetal post with riveted purple bands, and
an arm reaching forward to a round cage holding a glowing lime globe.
Front at +Y. Matches the planet-wall-4m look.
"""


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    metal = k.mat("metal", k.PL_METAL, "painted", wear=0.3)
    metal_l = k.mat("metal_l", k.PL_METAL_L, "metal")
    band = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="X")
    lamp = k.mat("lamp", k.SLUDGE, "glow", glow=2.5)

    # Square rock foot and a lime stripe band over it.
    k.box("foot", (0.8, 0.8, 0.36), at=(0, 0, 0.18), mat=rock, bevel=0.06)
    k.box("stripe", (0.8, 0.72, 0.22), at=(0, 0, 0.47), mat=stripe, bevel=0.02)
    k.box("foot_top", (0.72, 0.72, 0.1), at=(0, 0, 0.63), mat=band, bevel=0.03)

    # Post with a flange and riveted bands.
    k.cyl("flange", 0.22, 0.12, at=(0, -0.28, 0.72), mat=metal_l, verts=12, bevel=0)
    k.cyl("post", 0.11, 2.35, at=(0, -0.28, 1.9), mat=metal, verts=12, bevel=0)
    for z in (1.1, 1.9, 2.65):
        k.cyl(f"band{z}", 0.15, 0.14, at=(0, -0.28, z), mat=band, verts=12, bevel=0)
        for sx in (-1, 1):
            k.cyl(f"rivet{z}_{sx}", 0.04, 0.04, at=(sx * 0.15, -0.28, z), rot=(0, 90, 0), mat=metal_l, verts=8)

    # Arm reaching forward, with a diagonal brace back to the post.
    k.cyl("arm", 0.09, 0.9, at=(0, 0.08, 3.05), rot=(90, 0, 0), mat=metal, verts=12, bevel=0)
    k.box("brace", (0.1, 0.1, 0.7), at=(0, -0.12, 2.82), rot=(22, 0, 0), mat=metal, bevel=0.02)

    # Lamp head: glowing globe in a metal cage, cap and rings.
    k.sphere("globe", 0.22, at=(0, 0.48, 3.05), mat=lamp, segments=10)
    for dz in (-0.16, 0.16):
        k.torus(f"cage_ring{dz:+.2f}", 0.23, 0.04, at=(0, 0.48, 3.05 + dz), rot=(90, 0, 0), mat=metal_l, major=16, minor=6)
    for sx in (-1, 1):
        k.cyl(f"cage_bar{sx}", 0.04, 0.32, at=(sx * 0.23, 0.5, 3.05), mat=metal_l, verts=8)
    k.cyl("cap", 0.14, 0.1, at=(0, 0.48, 3.32), mat=band, verts=12, bevel=0)
    k.cyl("cap_top", 0.07, 0.08, at=(0, 0.48, 3.42), mat=metal_l, verts=8, bevel=0)
