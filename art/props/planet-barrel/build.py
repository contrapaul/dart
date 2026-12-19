"""Sludge barrel: gunmetal barrel, two ribs, purple band, half open lid
showing glowing lime sludge. Planet decor, front at +Y."""


def build(k):
    body_mat = k.mat("body", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    rib_mat = k.mat("rib", k.PL_METAL_L, "metal")
    band_mat = k.mat("band", k.PURPLE, "painted", wear=0.2)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    sludge = k.mat("sludge", k.SLUDGE, "glow", glow=2.0)
    # Body: outer wall, then inner wall down to the sludge level, closed.
    profile = [(0.02, 0.0), (0.32, 0.0), (0.36, 0.04), (0.36, 0.80),
               (0.34, 0.84), (0.30, 0.84), (0.30, 0.78), (0.02, 0.78)]
    k.lathe("body", profile, mat=body_mat, verts=20)
    k.cyl("sludge_top", 0.30, 0.04, at=(0, 0, 0.79), mat=sludge, verts=20)
    k.torus("rim", 0.365, 0.025, at=(0, 0, 0.84), mat=rib_mat, major=20, minor=6)
    for z in (0.28, 0.58):
        k.torus(f"rib{z}", 0.37, 0.025, at=(0, 0, z), mat=rib_mat, major=20, minor=6)
    k.torus("band", 0.37, 0.03, at=(0, 0, 0.43), mat=band_mat, major=20, minor=6)
    k.torus("foot", 0.36, 0.03, at=(0, 0, 0.03), mat=dark, major=20, minor=6)
    # Lid half open, hinged at the back, leaning back.
    k.cyl("lid", 0.34, 0.05, at=(0, -0.08, 0.88), rot=(-30, 0, 0), mat=body_mat, verts=20, bevel=0.01)
    for x in (-0.22, 0.22):
        k.cyl(f"hinge{x}", 0.035, 0.12, at=(x, -0.36, 0.86), rot=(0, 90, 0), mat=rib_mat, verts=8)
    for name, at, rot in (("bolt_f", (0, 0.39, 0.43), (90, 0, 0)), ("bolt_b", (0, -0.39, 0.43), (90, 0, 0)),
                           ("bolt_r", (0.39, 0, 0.43), (0, 90, 0)), ("bolt_l", (-0.39, 0, 0.43), (0, 90, 0))):
        k.cyl(name, 0.028, 0.02, at=at, rot=rot, mat=rib_mat, verts=8)
