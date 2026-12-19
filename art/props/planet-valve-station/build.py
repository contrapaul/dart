"""Valve station: three pipes rising into a box manifold, each topped
with a coloured valve wheel and a glowing gauge. Planet decor style."""


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    pipe_m = k.mat("pipe", k.PL_METAL, "painted", wear=0.3)
    rim = k.mat("rim", k.PL_METAL_L, "metal")
    band = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    gauge_m = k.mat("gauge", k.SLUDGE_MINT, "glow", glow=2.0)
    wheels = [k.mat("wheel_purple", k.PURPLE, "painted", wear=0.2),
              k.mat("wheel_teal", k.TEAL, "painted", wear=0.2),
              k.mat("wheel_lime", k.LIME, "painted", wear=0.2)]
    # Plinth and the manifold box.
    k.box("plinth", (1.5, 1.0, 0.15), at=(0, 0, 0.075), mat=rock, bevel=0.05)
    k.box("manifold", (1.3, 0.7, 0.45), at=(0, 0, 1.25), mat=panel, bevel=0.04)
    k.box("band", (1.34, 0.74, 0.12), at=(0, 0, 1.05), mat=band, bevel=0.02)
    for xs in (-0.5, 0.5):
        k.box(f"post{xs}", (0.12, 0.6, 0.9), at=(xs, 0, 0.6), mat=panel, bevel=0.03)
    for i, x in enumerate((-0.45, 0.0, 0.45)):
        k.cyl(f"pipe{i}", 0.11, 0.9, at=(x, 0, 0.6), mat=pipe_m, verts=12)
        k.cyl(f"flange{i}", 0.17, 0.08, at=(x, 0, 0.2), mat=rim, verts=12)
        k.cyl(f"flange_top{i}", 0.17, 0.08, at=(x, 0, 1.0), mat=rim, verts=12)
        # Stem up from the manifold, wheel on top.
        k.cyl(f"stem{i}", 0.05, 0.22, at=(x, 0, 1.59), mat=rim, verts=10)
        k.torus(f"wheel{i}", 0.2, 0.045, at=(x, 0, 1.76), mat=wheels[i], major=16, minor=5)
        k.box(f"spoke_x{i}", (0.38, 0.06, 0.06), at=(x, 0, 1.76), mat=wheels[i])
        k.box(f"spoke_y{i}", (0.06, 0.38, 0.06), at=(x, 0, 1.76), mat=wheels[i])
        k.cyl(f"hub{i}", 0.07, 0.08, at=(x, 0, 1.76), mat=rim, verts=10)
        # Gauge on the front face of the pipe.
        k.cyl(f"gauge_ring{i}", 0.09, 0.05, at=(x, 0.11, 0.85), rot=(90, 0, 0), mat=rim, verts=12)
        k.cyl(f"gauge{i}", 0.07, 0.06, at=(x, 0.115, 0.85), rot=(90, 0, 0), mat=gauge_m, verts=12)
