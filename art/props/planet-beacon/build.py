"""Warning beacon: a post with a glowing mint dome in a four-bar cage."""


def build(k):
    metal = k.mat("metal", k.PL_METAL, "painted", wear=0.3)
    metal_l = k.mat("metal_l", k.PL_METAL_L, "metal")
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    purple = k.mat("purple", k.PURPLE_D, "painted", wear=0.3)
    glow = k.mat("glow", k.SLUDGE_MINT, "glow", glow=2.5)
    # Base: rock foot, lime hazard stripe band, purple trim.
    k.box("foot", (0.6, 0.6, 0.18), at=(0, 0, 0.09), mat=rock, bevel=0.04)
    k.box("stripe", (0.52, 0.52, 0.22), at=(0, 0, 0.29), mat=stripe, bevel=0.02)
    k.box("trim", (0.52, 0.52, 0.08), at=(0, 0, 0.44), mat=purple, bevel=0.02)
    # Post with collars.
    k.cyl("post", 0.09, 1.55, at=(0, 0, 1.25), mat=metal, verts=12, bevel=0.01)
    for z in (0.55, 1.85):
        k.cyl(f"collar{z}", 0.13, 0.1, at=(0, 0, z), mat=metal_l, verts=12, bevel=0.01)
    # Beacon head: mount, glowing dome, cage rings and four bars.
    k.cyl("mount", 0.16, 0.12, at=(0, 0, 1.98), mat=metal_l, verts=12, bevel=0.01)
    k.sphere("dome", 0.17, at=(0, 0, 2.22), mat=glow, segments=10)
    for z in (2.06, 2.38):
        k.torus(f"ring{z}", 0.21, 0.028, at=(0, 0, z), mat=metal_l, major=16, minor=6)
    for i, a in enumerate((45, 135, 225, 315)):
        import math
        x, y = 0.21 * math.cos(math.radians(a)), 0.21 * math.sin(math.radians(a))
        k.cyl(f"bar{i}", 0.035, 0.34, at=(x, y, 2.22), mat=metal, verts=12)
    k.cyl("cap", 0.16, 0.1, at=(0, 0, 2.45), mat=purple, verts=12, bevel=0.02)
