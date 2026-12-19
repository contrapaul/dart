"""Shape signs: a rear post with three separate glowing shape plates."""


def build(k):
    metal = k.mat("metal", k.PL_METAL, "painted", wear=0.3)
    purple = k.mat("purple", k.PURPLE_D, "painted", wear=0.3)
    lime = k.mat("lime", k.LIME, "glow", glow=2.0)
    mint = k.mat("mint", k.SLUDGE_MINT, "glow", glow=2.0)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")

    k.box("base", (0.7, 0.4, 0.25), at=(0, 0, 0.125), mat=purple, bevel=0.05)
    k.box("stripe", (0.5, 0.36, 0.12), at=(0, 0, 0.31), mat=stripe)
    # Post behind the plates, at y -0.12; plates sit at y 0.02.
    k.box("post", (0.14, 0.14, 2.4), at=(0, -0.1, 1.45), mat=metal, bevel=0.03)
    k.box("post_cap", (0.24, 0.2, 0.08), at=(0, -0.1, 2.72), mat=purple, bevel=0.04)
    k.cyl("cap_lamp", 0.07, 0.04, at=(0, -0.12, 2.78), mat=lime, verts=12)

    arrow = [(-0.32, -0.09), (0.12, -0.09), (0.12, -0.2), (0.36, 0.0), (0.12, 0.2), (0.12, 0.09), (-0.32, 0.09)]
    tri = [(0.0, 0.2), (0.22, -0.16), (-0.22, -0.16)]
    plates = [(2.4, lime, "arrow"), (1.65, mint, "circle"), (0.9, lime, "tri")]
    for z, mat, shape in plates:
        k.box(f"plate{z}", (1.0, 0.08, 0.6), at=(0, 0.02, z), mat=metal, bevel=0.02)
        k.box(f"bracket{z}", (0.12, 0.08, 0.08), at=(0, -0.055, z), mat=purple)
        # One frame round the plate edge, 0.04 wide, flush with the sides.
        for dz in (-0.28, 0.28):
            k.box(f"frameh{z}_{dz}", (1.0, 0.08, 0.04), at=(0, 0.02, z + dz), mat=mat)
        for dx in (-0.48, 0.48):
            k.box(f"framev{z}_{dx}", (0.04, 0.08, 0.52), at=(dx, 0.02, z), mat=mat)
        for s in (-1, 1):
            y = 0.02 + s * 0.055
            if shape == "arrow":
                k.prism(f"arrow{z}_{s}", arrow, 0.03, at=(0, y, z), mat=lime)
            elif shape == "circle":
                k.cyl(f"circle{z}_{s}", 0.18, 0.03, at=(0, y, z), rot=(90, 0, 0), mat=mint, verts=16)
            else:
                k.prism(f"tri{z}_{s}", tri, 0.03, at=(0, y, z), mat=lime)
