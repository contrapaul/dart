"""Tank tower: a 3 m round tank on four braced legs, 9 m tall.

Gunmetal tank with purple bands and rims, a domed top, a front ladder,
a glowing lime level window, and a pipe dropping to the ground.
Front at +Y.
"""
import math



def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    band = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    cap = k.mat("cap", k.PURPLE, "painted", wear=0.2)
    light = k.mat("light", k.PL_METAL_L, "metal")
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    glow = k.mat("glow", k.SLUDGE, "glow", glow=2.5)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")

    k.box("pad", (4.0, 4.0, 0.25), at=(0, 0, 0.125), mat=rock, bevel=0.05)
    # Four legs on the pad, slightly splayed in plan by their foot plates.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"leg{sx}{sy}", 0.17, 3.9, at=(sx * 1.55, sy * 1.55, 2.2), mat=dark, verts=16, bevel=0.02)
            k.cyl(f"foot{sx}{sy}", 0.34, 0.18, at=(sx * 1.55, sy * 1.55, 0.34), mat=light, verts=16, bevel=0.03)
            k.cyl(f"top_plate{sx}{sy}", 0.3, 0.12, at=(sx * 1.55, sy * 1.55, 4.08), mat=light, verts=16)
    # Braces between legs on all four faces, two heights.
    for z in (1.3, 3.1):
        for s in (-1, 1):
            k.pipe(f"brace_x{s}_{z}", [(-1.55, s * 1.55, z), (1.55, s * 1.55, z)], 0.07, mat=light, verts=8)
            k.pipe(f"brace_y{s}_{z}", [(s * 1.55, -1.55, z), (s * 1.55, 1.55, z)], 0.07, mat=light, verts=8)
    # Tank: bottom plate, shell, dome, rims and bands.
    k.cyl("base_plate", 1.62, 0.25, at=(0, 0, 4.27), mat=dark, verts=24, bevel=0.03)
    k.cyl("shell", 1.5, 4.0, at=(0, 0, 6.15), mat=panel, verts=24)
    # A lathed dome from the shell's own rim (a sphere's facets did not match
    # the shell's and poked out below as a row of teeth).
    prof = [(1.52 * math.cos(math.radians(a)), 8.15 + 0.72 * math.sin(math.radians(a))) for a in range(0, 91, 15)]
    k.lathe("dome", prof[:-1] + [(0.0, 8.87)] + [(0.0, 8.15)], mat=cap, verts=24)
    for z in (4.45, 5.6, 6.75, 7.9):
        k.torus(f"band{z}", 1.5, 0.07, at=(0, 0, z), mat=band, major=24, minor=8)
    k.torus("rim_bottom", 1.52, 0.08, at=(0, 0, 4.4), mat=light, major=24, minor=8)
    k.cyl("hatch", 0.32, 0.2, at=(0, 0, 8.85), mat=dark, verts=16, bevel=0.02)
    k.pipe("vent", [(0.8, 0, 8.55), (0.8, 0, 8.9)], 0.09, mat=light, verts=8)
    # Hazard stripe band on the base plate edge, front and back.
    for s in (-1, 1):
        k.box(f"stripe{s}", (2.6, 0.1, 0.3), at=(0, s * 1.52, 4.27), mat=stripe, bevel=0.02)
    # Front ladder, rails and rungs from the pad to the dome hatch level.
    for sx in (-0.28, 0.28):
        k.box(f"rail{sx:+.2f}", (0.09, 0.09, 8.6), at=(sx, 1.66, 4.55), mat=light, bevel=0.02)
    for i, z in enumerate(range(1, 9)):
        k.cyl(f"rung{i}", 0.04, 0.56, at=(0, 1.66, 0.55 + i * 0.85), rot=(0, 90, 0), mat=light, verts=8)
    # Glowing lime level window down the front of the shell, framed.
    k.box("level_glow", (0.5, 0.08, 2.6), at=(0, 1.5, 6.15), mat=glow, bevel=0.02)
    for dx in (-0.32, 0.32):
        k.box(f"level_frame{dx:+.2f}", (0.09, 0.12, 2.8), at=(dx, 1.52, 6.15), mat=dark, bevel=0.02)
    for z in (5.0, 6.15, 7.3):
        k.box(f"level_div{z}", (0.64, 0.12, 0.09), at=(0, 1.52, z), mat=dark, bevel=0.01)
    # Pipe dropping from the tank side to the ground, with a valve wheel.
    k.pipe("drop", [(1.3, 0, 6.2), (1.75, 0, 6.2), (1.75, 0, 0.3)], 0.14, mat=dark, verts=12)
    k.cyl("valve_stem", 0.06, 0.3, at=(1.75, 0, 3.0), rot=(90, 0, 0), mat=light, verts=8)
    k.torus("valve_wheel", 0.18, 0.05, at=(1.75, 0.18, 3.0), rot=(90, 0, 0), mat=band, major=16, minor=8)
