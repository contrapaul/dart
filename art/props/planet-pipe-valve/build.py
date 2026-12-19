"""Pipe valve junction: round valve body with four pipe stubs, a big
purple valve wheel on top and a lime glow gauge. Planet factory style."""
import math


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    pipe_m = k.mat("pipe", k.PL_METAL, "painted", wear=0.3)
    rim = k.mat("rim", k.PL_METAL_L, "metal")
    band = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    wheel_m = k.mat("wheel", k.PURPLE, "painted", wear=0.2)
    gauge_m = k.mat("gauge", k.LIME, "glow", glow=2.0)

    k.box("plinth", (2.4, 2.4, 0.25), at=(0, 0, 0.125), mat=rock, bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"leg{sx}{sy}", (0.3, 0.3, 1.1), at=(sx * 0.55, sy * 0.55, 0.8), mat=panel, bevel=0.03)
    k.cyl("body", 0.8, 1.4, at=(0, 0, 2.0), mat=panel, verts=24, bevel=0.04)
    k.cyl("body_band", 0.84, 0.18, at=(0, 0, 1.55), mat=band, verts=24)
    k.cyl("body_rim", 0.86, 0.12, at=(0, 0, 2.68), mat=rim, verts=24)
    for axis, rot, sign in (("x", (0, 90, 0), 1), ("x", (0, 90, 0), -1),
                            ("y", (90, 0, 0), 1), ("y", (90, 0, 0), -1)):
        at = (sign * 0.95 if axis == "x" else 0, sign * 0.95 if axis == "y" else 0, 2.0)
        k.cyl(f"stub{axis}{sign}", 0.5, 0.9, at=at, rot=rot, mat=pipe_m, verts=20)
        end = (sign * 1.4 if axis == "x" else 0, sign * 1.4 if axis == "y" else 0, 2.0)
        k.cyl(f"flange{axis}{sign}", 0.65, 0.12, at=end, rot=rot, mat=rim, verts=20)
        collar = (sign * 1.15 if axis == "x" else 0, sign * 1.15 if axis == "y" else 0, 2.0)
        k.cyl(f"collar{axis}{sign}", 0.55, 0.12, at=collar, rot=rot, mat=band, verts=20)
        for a in range(6):
            ang = math.radians(a * 60 + 30)
            off, bz = 0.52 * math.cos(ang), 2.0 + 0.52 * math.sin(ang)
            if axis == "x":
                k.cyl(f"bolt{axis}{sign}_{a}", 0.05, 0.06, at=(sign * 1.46, off, bz), rot=rot, mat=rim, verts=8)
            else:
                k.cyl(f"bolt{axis}{sign}_{a}", 0.05, 0.06, at=(off, sign * 1.46, bz), rot=rot, mat=rim, verts=8)
    k.cyl("stem", 0.12, 0.55, at=(0, 0, 2.95), mat=rim, verts=12)
    k.torus("wheel", 0.55, 0.09, at=(0, 0, 3.35), mat=wheel_m)
    k.box("spoke_x", (1.05, 0.09, 0.09), at=(0, 0, 3.35), mat=wheel_m)
    k.box("spoke_y", (0.09, 1.05, 0.09), at=(0, 0, 3.35), mat=wheel_m)
    k.cyl("hub", 0.14, 0.12, at=(0, 0, 3.35), mat=rim, verts=12)
    k.cyl("gauge_ring", 0.28, 0.08, at=(0.57, 0.57, 2.25), rot=(90, 0, -45), mat=rim, verts=16)
    k.cyl("gauge", 0.22, 0.09, at=(0.59, 0.59, 2.25), rot=(90, 0, -45), mat=gauge_m, verts=16)
    k.box("plinth_trim", (2.44, 2.44, 0.08), at=(0, 0, 0.29), mat=band, bevel=0.02)
