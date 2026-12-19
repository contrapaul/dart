"""Foam pod rack: three foam pods in a row on a shared riveted base,
with a pipe along the back and a gantry rail over the top. Front at +Y.
Size 5.0 x 2.0 x 3.5 m.
"""

def build(k):
    metal = k.mat("metal", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    trim = k.mat("trim", k.PL_METAL_L, "metal")
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    band_m = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    cap_m = k.mat("cap", k.PURPLE, "painted", wear=0.2)
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    core_m = k.mat("core", k.SLUDGE_MINT, "glow", glow=2.0)
    foam = k.mat("foam", k.PURPLE, "foam")
    lamp_m = k.mat("lamp", k.SLUDGE, "glow", glow=2.5)

    # Shared rock foot, metal plinth and a hazard stripe band.
    k.box("foot", (5.0, 2.0, 0.3), at=(0, 0, 0.15), mat=rock, bevel=0.06)
    k.box("plinth", (4.8, 1.8, 0.2), at=(0, 0, 0.4), mat=dark, bevel=0.04)
    k.box("stripe", (4.8, 1.84, 0.16), at=(0, 0, 0.58), mat=stripe, bevel=0.02)

    # Three pods, same look as planet-foam-pod, standing on the plinth.
    for i, x in enumerate((-1.65, 0.0, 1.65)):
        p = f"pod{i}"
        k.cyl(p + "_base", 0.7, 0.18, at=(x, 0, 0.59), mat=metal, verts=16, bevel=0.03)
        k.cyl(p + "_caplo", 0.55, 0.35, at=(x, 0, 0.85), mat=metal, verts=16, bevel=0.03)
        k.sphere(p + "_caplo_top", 0.55, at=(x, 0, 1.02), mat=metal, scale=(1, 1, 0.45), segments=8)
        k.cyl(p + "_rimlo", 0.58, 0.08, at=(x, 0, 1.02), mat=trim, verts=24)
        k.cyl(p + "_caphi", 0.55, 0.35, at=(x, 0, 2.55), mat=metal, verts=16, bevel=0.03)
        k.sphere(p + "_caphi_top", 0.55, at=(x, 0, 2.72), mat=metal, scale=(1, 1, 0.45), segments=8)
        k.cyl(p + "_rimhi", 0.58, 0.08, at=(x, 0, 2.55), mat=trim, verts=24)
        k.tube(p + "_band", 0.6, 0.53, 0.09, at=(x, 0, 2.15), mat=band_m, verts=24)
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.cyl(p + f"_post{sx}{sy}", 0.1, 1.55, at=(x + sx * 0.42, sy * 0.42, 1.77), mat=metal, verts=12, bevel=0.02)
        k.cyl(p + "_core", 0.24, 1.4, at=(x, 0, 1.77), mat=core_m, verts=16)
        k.foam_growth(p + "_lump", (0.72, 0.72, 0.6), at=(x, 0.05, 1.35), mat=foam, seed=3 + i, count=5)

    # Pipe along the back, dropping to each pod.
    k.pipe("backpipe", [(-2.4, -0.85, 2.9), (2.4, -0.85, 2.9)], 0.11, mat=trim)
    for x in (-1.65, 0.0, 1.65):
        k.pipe(f"drop{x:+.2f}", [(x, -0.85, 2.9), (x, -0.5, 2.6), (x, 0, 2.55)], 0.09, mat=metal)

    # Gantry: end posts, top beam and cross beams.
    for sx in (-1, 1):
        k.box(f"gantry_post{sx}", (0.22, 0.22, 3.5), at=(sx * 2.24, 0, 1.75), mat=dark, bevel=0.04)
        k.box(f"gantry_foot{sx}", (0.4, 0.6, 0.25), at=(sx * 2.24, 0, 0.125), mat=rock, bevel=0.04)
    k.box("gantry_beam", (5.0, 0.28, 0.28), at=(0, 0, 3.36), mat=metal, bevel=0.04)
    k.box("gantry_stripe", (5.0, 0.3, 0.12), at=(0, 0, 3.2), mat=stripe, bevel=0.02)
    for sx in (-1, 1):
        k.box(f"gantry_cross{sx}", (0.22, 2.0, 0.22), at=(sx * 2.24, 0, 3.36), mat=metal, bevel=0.03)
    k.box("gantry_cap", (5.0, 0.3, 0.1), at=(0, 0, 3.45), mat=cap_m, bevel=0.03)

    # Three sludge lamps on the front of the beam, in metal rings.
    for x in (-1.65, 0.0, 1.65):
        k.cyl(f"lamp_ring{x:+.2f}", 0.16, 0.08, at=(x, 0.17, 3.34), rot=(90, 0, 0), mat=trim, verts=12, bevel=0.02)
        k.sphere(f"lamp{x:+.2f}", 0.12, at=(x, 0.17, 3.34), mat=lamp_m, segments=12, scale=(1, 0.45, 1))
    # Rivets along the front of the plinth.
    for x in (-2.2, -1.4, -0.7, 0.0, 0.7, 1.4, 2.2):
        k.cyl(f"rivet{x:+.2f}", 0.045, 0.04, at=(x, 0.92, 0.4), rot=(90, 0, 0), mat=trim, verts=8)
