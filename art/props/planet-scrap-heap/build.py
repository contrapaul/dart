"""Scrap heap: old machine parts piled 3.0 x 3.0 x 1.5 m, front at +Y."""


def build(k):
    metal = k.mat("metal", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    purple = k.mat("purple", k.PURPLE, "painted", wear=0.2)
    steel = k.mat("steel", k.STEEL, "metal")
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    glow = k.mat("sludge", k.SLUDGE, "glow", glow=2.0)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")

    # Ground mound of scrap: rock base with tilted panels leaning on it.
    k.rock("base", (2.6, 2.4, 0.7), at=(0, 0, 0.32), mat=rock, seed=4)
    k.box("panel1", (1.4, 0.08, 1.0), at=(-0.7, 0.55, 0.75), rot=(-18, 0, 12), mat=metal, bevel=0.03)
    k.box("panel2", (1.2, 0.08, 0.9), at=(0.75, -0.5, 0.7), rot=(14, 0, -20), mat=purple, bevel=0.03)
    k.box("panel3", (1.0, 0.08, 0.8), at=(0.2, 0.7, 0.45), rot=(-8, 0, 40), mat=dark, bevel=0.03)
    # Barrel on its side, axis along X, at the front left.
    k.cyl("barrel", 0.42, 1.1, at=(-0.95, 0.85, 0.42), rot=(0, 90, 0), mat=purple, verts=20, bevel=0.03)
    k.torus("barrel_rim1", 0.42, 0.04, at=(-1.45, 0.85, 0.42), rot=(0, 90, 0), mat=steel)
    k.torus("barrel_rim2", 0.42, 0.04, at=(-0.45, 0.85, 0.42), rot=(0, 90, 0), mat=steel)
    # Bent pipe pieces resting on the heap.
    k.pipe("pipe1", [(-1.2, -0.9, 0.35), (-0.6, -0.9, 0.6), (0.1, -0.7, 0.55), (0.6, -0.9, 0.3)], 0.09, mat=steel)
    k.pipe("pipe2", [(0.9, 0.9, 0.3), (0.5, 0.6, 0.7), (-0.2, 0.8, 0.65)], 0.08, mat=dark)
    # Broken valve wheel leaning on a short post, front right.
    k.cyl("post", 0.07, 0.8, at=(1.05, 0.55, 0.4), mat=steel, verts=12)
    k.torus("wheel", 0.34, 0.06, at=(1.05, 0.62, 1.05), rot=(70, 0, 0), mat=purple)
    for a in range(4):
        k.box(f"spoke{a}", (0.06, 0.06, 0.62), at=(1.05, 0.62, 1.05), rot=(70, 0, a * 45), mat=steel)
    # Glowing lime puddle, low in a shallow dish on the right.
    k.cyl("dish", 0.55, 0.12, at=(0.95, -0.9, 0.06), mat=dark, verts=20, bevel=0.03)
    k.cyl("puddle", 0.47, 0.06, at=(0.95, -0.9, 0.11), mat=glow, verts=20)
    for i, (bx, by) in enumerate(((0.7, -0.9), (1.2, -0.85), (0.95, -1.1))):
        k.sphere(f"bubble{i}", 0.09, at=(bx, by, 0.16), mat=glow, segments=10)
    # Foot planks front and back, so the heap spans the full 3 m depth.
    k.box("foot_front", (1.4, 0.16, 0.12), at=(-0.3, 1.42, 0.06), mat=dark, bevel=0.03)
    k.box("foot_back", (1.2, 0.16, 0.12), at=(0.4, -1.42, 0.06), mat=metal, bevel=0.03)
    # A gear on the heap for detail. (Pairs of bolts on the panels read as
    # eyes, so there are none: Claude's review.)
    k.cyl("gear", 0.28, 0.1, at=(-0.1, -0.35, 0.85), rot=(20, 0, 0), mat=steel, verts=16, bevel=0.02)
