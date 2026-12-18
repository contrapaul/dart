"""Garden gate: two brick pillars with cream caps and glowing lamps, and a
teal sliding gate parked half open behind the right pillar, leaving a 1.9 m
clear opening on the left. Garden wall stubs on the outer sides join a wall
run. Front at +Y, pillars at x +-1.65, total height 2.2 m."""


def build(k):
    brick = k.mat("brick", k.CONCRETE, "brick", colour2=k.CONCRETE_L)
    base = k.mat("base", k.CONCRETE_D, "concrete")
    cream = k.mat("cream", k.CREAM, "plastic", wear=0.3)
    teal = k.mat("teal", k.TEAL, "painted", wear=0.4)
    lampm = k.mat("lampm", k.CORE, "glow", glow=2)

    # Pillars at x +-1.65, 0.7 m wide, inner faces at +-1.3.
    for s in (-1, 1):
        x = s * 1.65
        k.box(f"plinth{s}", (0.76, 0.46, 0.25), at=(x, 0, 0.125), mat=base, bevel=0.03)
        k.box(f"body{s}", (0.7, 0.36, 1.3), at=(x, 0, 0.9), mat=brick, bevel=0.03)
        for i, dx in enumerate((-0.2, 0.0, 0.2)):
            k.box(f"deco{s}_{i}", (0.12, 0.44, 0.12), at=(x + dx, 0, 1.08), mat=cream, bevel=0.01)
        k.box(f"band{s}", (0.76, 0.42, 0.1), at=(x, 0, 1.25), mat=cream, bevel=0.02)
        k.box(f"cap{s}", (0.8, 0.5, 0.12), at=(x, 0, 1.61), mat=cream, bevel=0.04)
        k.box(f"collar{s}", (0.3, 0.3, 0.06), at=(x, 0, 1.7), mat=cream, bevel=0.01)
        k.box(f"lamp{s}", (0.24, 0.24, 0.32), at=(x, 0, 1.89), mat=lampm, bevel=0.02)
        k.box(f"lampcap{s}", (0.32, 0.32, 0.15), at=(x, 0, 2.125), mat=cream, bevel=0.03)

        # Garden wall stub outside each pillar, 0.6 m long, top at z 1.2.
        sx = s * 2.3
        k.box(f"stub{s}", (0.6, 0.36, 1.08), at=(sx, 0, 0.54), mat=brick, bevel=0.02)
        k.box(f"stubcap{s}", (0.66, 0.44, 0.12), at=(sx, 0, 1.14), mat=cream, bevel=0.03)

    # Sliding gate, half open: a 1.6 m panel at y -0.30 (just behind the
    # pillars), from x +0.6 to +2.2, so half of it slid behind the right
    # pillar. The opening x -1.3 to +0.6 stays clear down to the floor.
    gy = -0.30
    k.box("stile_l", (0.08, 0.08, 1.2), at=(0.64, gy, 0.65), mat=teal, bevel=0.015)
    k.box("stile_r", (0.08, 0.08, 1.2), at=(2.16, gy, 0.65), mat=teal, bevel=0.015)
    k.box("gate_top", (1.6, 0.08, 0.08), at=(1.4, gy, 1.21), mat=teal, bevel=0.015)
    k.box("gate_bottom", (1.6, 0.08, 0.08), at=(1.4, gy, 0.09), mat=teal, bevel=0.015)
    for i in range(9):
        px = 0.755 + 0.15 * i
        k.box(f"bar{i}", (0.06, 0.06, 1.12), at=(px, gy, 0.65), mat=teal, bevel=0.01)
    for i, wx in enumerate((0.9, 1.9)):
        k.cyl(f"wheel{i}", 0.06, 0.06, at=(wx, gy, 0.06), rot=(90, 0, 0), mat=cream, verts=12)
