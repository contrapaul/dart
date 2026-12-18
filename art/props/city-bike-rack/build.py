"""City bike rack: steel U loops on a concrete strip, three upright city bikes
in their own colours, front baskets, thick tyres and mudguards."""
import math


def build(k):
    pad = k.mat("pad", k.CONCRETE, "concrete")
    steel = k.mat("steel", k.STEEL, "painted")
    hubm = k.mat("hub", k.STEEL_L, "plastic")
    tyre = k.mat("tyre", k.CHARCOAL, "rubber")
    cream = k.mat("cream", k.CREAM, "plastic")
    bcols = [k.mat("bike0", k.RED, "painted"),
             k.mat("bike1", k.SKY, "painted"),
             k.mat("bike2", k.PURPLE_L, "painted")]

    k.box("pad", (2.9, 0.5, 0.12), at=(0, 0, 0.06), mat=pad, bevel=0.03)
    for i, hx in enumerate((-0.9, 0.0, 0.9)):
        k.pipe(f"hoop{i}", [(hx - 0.28, 0, 0.06), (hx - 0.28, 0, 0.50),
                            (hx - 0.17, 0, 0.62), (hx, 0, 0.645),
                            (hx + 0.17, 0, 0.62), (hx + 0.28, 0, 0.50),
                            (hx + 0.28, 0, 0.06)], 0.055, mat=steel,
               verts=10, joints=False)

    def bike(n, x0):
        c = bcols[n]

        def C(name, r, h, at, m, rot=(0, 90, 0), v=12):
            k.cyl(name, r, h, at=(x0 + at[0], at[1], 0.12 + at[2]),
                  rot=rot, mat=m, verts=v)

        for tag, wy in (("r", -0.27), ("f", 0.27)):
            k.torus(f"tyre{tag}{n}", 0.27, 0.06, at=(x0, wy, 0.45),
                    rot=(0, 90, 0), mat=tyre, major=16, minor=6)
            C(f"hub{tag}{n}", 0.09, 0.10, (0, wy, 0.33), hubm)
            for s, ang in enumerate((0, 60, 120)):
                k.box(f"spoke{s}{tag}{n}", (0.035, 0.035, 0.42),
                      at=(x0, wy, 0.45), rot=(ang, 0, 0), mat=hubm)
        k.pipe(f"frameA{n}", [(x0, -0.27, 0.45), (x0, -0.02, 0.42),
                              (x0, -0.16, 0.94)], 0.03, mat=c, verts=10,
               joints=False)
        k.pipe(f"frameB{n}", [(x0, -0.16, 0.94), (x0, 0.24, 0.90),
                              (x0, -0.02, 0.42)], 0.03, mat=c, verts=10,
               joints=False)
        k.pipe(f"frameC{n}", [(x0, -0.27, 0.45), (x0, -0.16, 0.94)],
               0.03, mat=c, verts=10)
        k.pipe(f"fork{n}", [(x0, 0.24, 0.90), (x0, 0.27, 0.45)],
               0.03, mat=c, verts=10)
        k.pipe(f"stem{n}", [(x0, 0.24, 0.90), (x0, 0.28, 1.04)],
               0.03, mat=c, verts=10, joints=False)
        k.box(f"saddle{n}", (0.13, 0.28, 0.07), at=(x0, -0.16, 0.975),
              mat=tyre, bevel=0.03)
        C(f"bars{n}", 0.025, 0.50, (0, 0.28, 0.92), steel)
        for sg in (-1, 1):
            C(f"grip{sg}{n}", 0.035, 0.10, (sg * 0.21, 0.28, 0.92), tyre)
        for tag, wy in (("r", -0.27), ("f", 0.27)):
            pts = []
            for a in range(-50, 51, 25):
                t = math.radians(a)
                pts.append((x0, wy + 0.36 * math.sin(t),
                            0.45 + 0.36 * math.cos(t)))
            k.pipe(f"guard{tag}{n}", pts, 0.028, mat=c, verts=8, joints=False)
        C(f"crank{n}", 0.03, 0.16, (0, -0.02, 0.30), steel)
        for sg in (-1, 1):
            k.box(f"pedal{sg}{n}", (0.10, 0.07, 0.035),
                  at=(x0 + sg * 0.10, -0.02, 0.42), mat=tyre)
        k.box(f"basket{n}", (0.32, 0.20, 0.16), at=(x0, 0.38, 0.88),
              mat=cream, bevel=0.02)
        k.box(f"baskrim{n}", (0.34, 0.22, 0.03), at=(x0, 0.38, 0.955),
              mat=steel, bevel=0.01)

    bike(0, -0.9)
    bike(1, 0.0)
    bike(2, 0.9)
