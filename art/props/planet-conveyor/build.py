"""Foam conveyor: 4 m belt along X at 1 m height on short legs."""


def build(k):
    frame = k.mat("frame", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    belt = k.mat("belt", k.PL_METAL_D, "rubber")
    steel = k.mat("steel", k.PL_METAL_L, "metal")
    purple = k.mat("foam_p", k.PURPLE, "foam")
    lime = k.mat("foam_l", k.LIME, "foam")
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")

    # Side frames and belt.
    for s in (-1, 1):
        k.box(f"frame{s}", (4.0, 0.12, 0.22), at=(0, s * 0.74, 1.02), mat=frame, bevel=0.04)
        k.box(f"trim{s}", (4.0, 0.04, 0.08), at=(0, s * 0.78, 1.12), mat=steel, bevel=0.02)
    k.box("belt", (3.7, 1.36, 0.06), at=(0, 0, 1.02), mat=belt, bevel=0.02)
    # End pulleys and return roller under the belt.
    for x in (-1.85, 1.85):
        k.cyl(f"pulley{x:+.2f}", 0.14, 1.36, at=(x, 0, 0.98), rot=(90, 0, 0), mat=dark, verts=16, bevel=0.02)
    for x in (-1.5, -0.75, 0.0, 0.75, 1.5):
        k.cyl(f"roller{x:+.2f}", 0.07, 1.3, at=(x, 0, 0.94), rot=(90, 0, 0), mat=steel, verts=12)
    # Legs at the ends and middle, with feet and a cross bar.
    for x in (-1.8, 0.0, 1.8):
        for s in (-1, 1):
            k.box(f"leg{x:+.1f}_{s}", (0.14, 0.14, 0.95), at=(x, s * 0.68, 0.48), mat=dark, bevel=0.03)
            k.box(f"foot{x:+.1f}_{s}", (0.28, 0.24, 0.08), at=(x, s * 0.68, 0.04), mat=frame, bevel=0.03)
        k.box(f"cross{x:+.1f}", (0.12, 1.3, 0.1), at=(x, 0, 0.25), mat=dark, bevel=0.02)
    # Hazard stripe band across the front frame.
    k.box("stripe", (4.0, 0.02, 0.12), at=(0, 0.79, 0.94), mat=stripe, bevel=0.01)
    # Four foam lumps on the belt, two purple and two lime.
    k.foam_growth("lump1", (0.55, 0.55, 0.35), at=(-1.5, 0, 1.05), mat=purple, seed=1, count=3)
    k.foam_growth("lump2", (0.55, 0.55, 0.35), at=(-0.5, 0, 1.05), mat=lime, seed=2, count=3)
    k.foam_growth("lump3", (0.55, 0.55, 0.35), at=(0.5, 0, 1.05), mat=purple, seed=3, count=3)
    k.foam_growth("lump4", (0.55, 0.55, 0.35), at=(1.5, 0, 1.05), mat=lime, seed=4, count=3)
