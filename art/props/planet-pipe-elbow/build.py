import math

"""Big pipe elbow: a 90 degree bend for the Big pipe, 1 m across,
centre 2 m up, ends at the -X and +Y edges, flanged ends, one saddle
support under the bend. Front at +Y."""


def build(k):
    metal = k.mat("metal", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    light = k.mat("light", k.PL_METAL_L, "metal")
    purple = k.mat("purple", k.PURPLE_D, "painted", wear=0.3)
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    glow = k.mat("glow", k.SLUDGE, "glow", glow=2.5)
    teal = k.mat("teal", k.TEAL, "painted", wear=0.3)

    # Two legs meeting at the bend corner, centre z 2.0.
    k.pipe("pipe", [(-1.25, -0.5, 2.0), (0.5, -0.5, 2.0), (0.5, 1.25, 2.0)],
            0.5, mat=metal, verts=24)
    # Flanged ends: tube, rim, and bolts round each face.
    for axis, pos, rot in (("x", -1.17, (0, 90, 0)), ("y", 1.17, (90, 0, 0))):
        k.tube(f"flange_{axis}", 0.65, 0.44, 0.16, at=(pos if axis == "x" else 0.5, -0.5 if axis == "x" else pos, 2.0), rot=rot, mat=dark, verts=24)
        k.cyl(f"rim_{axis}", 0.65, 0.04, at=(pos - 0.07 if axis == "x" else 0.5, -0.5 if axis == "x" else pos + 0.07, 2.0), rot=rot, mat=light, verts=24)
        for i in range(8):
            a = 2 * math.pi * i / 8
            if axis == "x":
                at = (-1.25, -0.5 + 0.55 * math.cos(a), 2.0 + 0.55 * math.sin(a))
            else:
                at = (0.5 + 0.55 * math.cos(a), 1.25, 2.0 + 0.55 * math.sin(a))
            k.cyl(f"bolt_{axis}_{i}", 0.04, 0.04, at=at, rot=rot, mat=light, verts=8)
    # Glow band and teal trims on the X leg.
    k.torus("glow_band", 0.52, 0.06, at=(-0.6, -0.5, 2.0), rot=(0, 90, 0), mat=glow)
    k.torus("trim", 0.51, 0.05, at=(-0.25, -0.5, 2.0), rot=(0, 90, 0), mat=teal)
    # Saddle support under the bend corner.
    k.box("foot", (1.2, 1.2, 0.3), at=(0.5, -0.5, 0.15), mat=rock, bevel=0.05)
    k.box("leg", (0.7, 0.7, 1.25), at=(0.5, -0.5, 0.95), mat=dark, bevel=0.04)
    k.box("cradle", (0.85, 0.85, 0.18), at=(0.5, -0.5, 1.55), mat=light, bevel=0.03)
    k.torus("clamp_x", 0.52, 0.05, at=(0.25, -0.5, 2.0), rot=(0, 90, 0), mat=purple)
    k.torus("clamp_y", 0.52, 0.05, at=(0.5, -0.25, 2.0), rot=(90, 0, 0), mat=purple)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    k.box("leg_stripe", (0.72, 0.72, 0.14), at=(0.5, -0.5, 0.5), mat=stripe, bevel=0.02)
    k.torus("glow_band_y", 0.52, 0.06, at=(0.5, 0.6, 2.0), rot=(90, 0, 0), mat=glow)
    k.cyl("lamp", 0.14, 0.08, at=(0.5, -1.1, 0.34), rot=(90, 0, 0), mat=glow, verts=16)
