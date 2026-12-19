"""Ground vent: a low round rock mound with a glowing hole and foam puffs."""
import math


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    rim_m = k.mat("rim", k.PL_METAL, "painted", wear=0.3)
    bolt_m = k.mat("bolt", k.PL_METAL_L, "metal")
    inner = k.mat("inner", k.PL_METAL_D, "panel", colour2=k.PL_METAL, wear=0.3)
    glow = k.mat("glow", k.SLUDGE_MINT, "glow", glow=2)
    puff_m = k.mat("puff", "#d8fff4", "foam")
    trim = k.mat("trim", k.PURPLE, "painted", wear=0.2)

    # Rock foot and a lathe mound with a flat bottom at z 0.
    k.cyl("foot", 0.78, 0.12, at=(0, 0, 0.06), mat=rock, verts=16, bevel=0.03)
    mound = k.lathe("mound", [(0, 0), (0.78, 0), (0.78, 0.08), (0.72, 0.20),
                              (0.60, 0.32), (0.50, 0.38), (0.44, 0.40)], mat=rock, verts=16)
    hole = k.cyl("hole", 0.36, 0.5, at=(0, 0, 0.35), mat=rock, verts=16)
    k.cut(mound, hole)
    # Glowing disc at the bottom of the hole and a dark inner wall.
    k.cyl("glow_disc", 0.35, 0.05, at=(0, 0, 0.24), mat=glow, verts=16)
    k.tube("inner_wall", 0.38, 0.35, 0.20, at=(0, 0, 0.33), mat=inner, verts=16)
    # Metal rim, purple trim ring and bolts around the rim.
    k.torus("rim", 0.42, 0.07, at=(0, 0, 0.40), mat=rim_m, major=16, minor=6)
    k.torus("trim_ring", 0.50, 0.035, at=(0, 0, 0.32), mat=trim, major=16, minor=5)
    for i in range(8):
        a = math.pi * i / 4
        k.cyl(f"bolt{i}", 0.035, 0.05, at=(0.42 * math.cos(a), 0.42 * math.sin(a), 0.46), mat=bolt_m, verts=8)
    # Three wide, flat steam puffs rising above the hole, growing and
    # drifting sideways. Centres stay low enough that the top puff ends
    # under the 0.8 m catalogue height.
    for i, (r, x, y, z) in enumerate(((0.18, 0, 0, 0.18), (0.26, 0.12, 0.08, 0.40), (0.34, 0.25, -0.06, 0.62))):
        k.sphere(f"puff{i}", r, at=(x, y, z), mat=puff_m, scale=(1, 1, 0.5), segments=8)
