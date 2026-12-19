"""Mixing vat: open 4 m vat of glowing lime sludge, bridge motor and paddle."""
import math


def build(k):
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    light = k.mat("light", k.PL_METAL_L, "metal")
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    purple = k.mat("purple", k.PURPLE, "painted", wear=0.2)
    teal = k.mat("teal", k.TEAL, "painted", wear=0.2)
    sludge = k.mat("sludge", k.SLUDGE, "glow", glow=2)
    foam_p = k.mat("foam_p", k.PURPLE, "foam")
    foam_l = k.mat("foam_l", k.LIME, "foam")
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")

    # Rock plinth and gunmetal vat shell (lathe, closed bottom).
    k.cyl("plinth", 2.25, 0.4, at=(0, 0, 0.2), mat=rock, verts=24, bevel=0.05)
    k.lathe("vat", [(0, 0.4), (1.9, 0.4), (2.0, 0.55), (2.0, 3.5), (2.08, 3.55), (2.08, 3.75), (1.95, 3.75), (1.95, 3.0), (0, 3.0)], at=(0, 0, 0), mat=panel, verts=24)
    # Glowing sludge surface just below the rim, with foam lumps.
    k.cyl("sludge_top", 1.88, 0.1, at=(0, 0, 3.32), mat=sludge, verts=24)
    k.foam_growth("foam_a", (0.9, 0.9, 0.45), at=(-1.1, 0.7, 3.35), mat=foam_p, seed=3, count=6)
    k.foam_growth("foam_b", (0.8, 0.8, 0.4), at=(0.9, -0.8, 3.35), mat=foam_l, seed=5, count=6)
    k.foam_growth("foam_c", (0.7, 0.7, 0.35), at=(0.2, 1.2, 3.35), mat=foam_p, seed=7, count=5)
    # Riveted bands round the shell.
    for z in (1.2, 2.4):
        k.torus(f"band{z}", 2.02, 0.07, at=(0, 0, z), mat=purple)
        for i in range(12):
            a = i * 30
            k.cyl(f"rivet{z}_{i}", 0.045, 0.05, at=(2.06 * math.cos(math.radians(a)), 2.06 * math.sin(math.radians(a)), z), rot=(90, 0, 0), mat=light, verts=8)
    # Bridge across the top (along X), motor on it, shaft and paddle.
    k.box("bridge", (4.4, 0.5, 0.25), at=(0, 0, 4.0), mat=dark, bevel=0.04)
    k.box("bridge_cap", (4.5, 0.6, 0.12), at=(0, 0, 4.18), mat=purple, bevel=0.03)
    k.cyl("motor", 0.55, 0.9, at=(0, 0, 4.55), mat=teal, verts=16, bevel=0.03)
    k.cyl("motor_top", 0.32, 0.16, at=(0, 0, 4.92), mat=dark, verts=12)
    # Six upright ribs round the motor (a row of slits across it read as eyes).
    for i in range(6):
        a = math.radians(i * 60 + 30)
        k.box(f"fin{i}", (0.08, 0.08, 0.7), at=(0.56 * math.cos(a), 0.56 * math.sin(a), 4.55), rot=(0, 0, i * 60 + 30), mat=light, bevel=0.02)
    # Bridge end posts down to the rim, and a lamp row of three on the cap.
    for s in (-1, 1):
        k.box(f"post{s}", (0.3, 0.42, 0.55), at=(s * 2.1, 0, 3.62), mat=dark, bevel=0.03)
    lamp = k.mat("lamp", k.SLUDGE_MINT, "glow", glow=2.5)
    for i, x in enumerate((-1.6, 0, 1.6)):
        k.cyl(f"lamp_ring{i}", 0.14, 0.06, at=(x, 0, 4.28), mat=light, verts=12)
        k.cyl(f"lamp{i}", 0.1, 0.1, at=(x, 0, 4.33), mat=lamp, verts=12)
    # Hazard stripe ring low on the shell, a feed pipe on the front, and a ladder.
    k.torus("stripe", 2.03, 0.06, at=(0, 0, 0.85), mat=stripe)
    k.pipe("feed", [(2.0, 1.2, 0.8), (2.05, 1.9, 0.8), (2.05, 1.9, 2.6)], 0.09, mat=teal, verts=12)
    k.box("ladder_a", (0.08, 0.08, 2.4), at=(-1.55, 2.02, 2.0), mat=light, bevel=0.02)
    k.box("ladder_b", (0.08, 0.08, 2.4), at=(-1.15, 2.02, 2.0), mat=light, bevel=0.02)
    for i in range(7):
        k.box(f"rung{i}", (0.48, 0.06, 0.07), at=(-1.35, 2.04, 1.0 + i * 0.32), mat=light, bevel=0.01)
    k.cyl("shaft", 0.11, 1.2, at=(0, 0, 3.55), mat=light, verts=12)
    k.box("paddle_h", (2.4, 0.16, 0.5), at=(0, 0, 2.95), mat=dark, bevel=0.03)
    k.box("paddle_v", (0.16, 2.4, 0.5), at=(0, 0, 2.95), mat=purple, bevel=0.03)
