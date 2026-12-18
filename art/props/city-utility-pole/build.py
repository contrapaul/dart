"""Utility pole: chunky tapered concrete pole, two steel crossarms with
insulators, a transformer drum, step pegs, a streetlight and cable stubs."""


def build(k):
    conc = k.mat("conc", k.CONCRETE, "concrete")
    steel = k.mat("steel", k.STEEL, "metal")
    teal = k.mat("teal", k.TEAL_D, "painted")
    cream = k.mat("cream", k.CREAM, "plastic")
    ink = k.mat("ink", k.INK, "rubber")
    # Concrete foot, then the tapered pole (r 0.2 base to 0.13 top), flat cap.
    k.cyl("foot", 0.34, 0.24, at=(0, 0, 0.12), mat=conc, verts=24, bevel=0.03)
    k.cyl("pole", 0.2, 8.7, at=(0, 0, 4.55), mat=conc, r2=0.13, verts=16, bevel=0.02)
    k.cyl("cap", 0.16, 0.1, at=(0, 0, 8.95), mat=conc, verts=16, bevel=0.015)
    # Cream band at 2.5 m.
    k.cyl("band", 0.195, 0.14, at=(0, 0, 2.5), mat=cream, verts=16, bevel=0.01)
    # Two crossarms along X, 1.4 m, steel, three insulators each.
    for name, z in (("arm_hi", 7.4), ("arm_lo", 6.3)):
        k.box(name, (1.4, 0.14, 0.14), at=(0, 0, z), mat=steel, bevel=0.02)
        for x in (-0.55, 0.0, 0.55):
            k.cyl(f"ins_{name}_{x}", 0.07, 0.2, at=(x, 0, z + 0.17), mat=cream,
                  verts=12, bevel=0.01)
            k.cyl(f"cap_{name}_{x}", 0.045, 0.05, at=(x, 0, z + 0.295), mat=ink,
                  verts=12)
    # Transformer drum on the +Y side, steel light with two teal bands.
    k.box("bracket", (0.14, 0.45, 0.14), at=(0, 0.22, 6.1), mat=steel, bevel=0.015)
    k.cyl("drum", 0.32, 0.8, at=(0, 0.45, 6.1),
          mat=k.mat("drl", k.STEEL_L, "painted"), verts=16, bevel=0.02)
    for z in (5.78, 6.42):
        k.cyl(f"drumband{z}", 0.335, 0.08, at=(0, 0.45, z), mat=teal, verts=16, bevel=0.01)
    # Streetlight: 1.2 m arm toward +Y at z 5, lamp head with glowing underside.
    k.pipe("lamp_arm", [(0, 0.05, 5.0), (0, 0.6, 5.08), (0, 1.15, 5.0)], 0.05,
           mat=steel, verts=10)
    k.box("lamp_head", (0.22, 0.5, 0.16), at=(0, 1.35, 4.95), mat=steel, bevel=0.02)
    k.box("lamp_glow", (0.16, 0.4, 0.04), at=(0, 1.35, 4.85),
          mat=k.mat("bulb", k.CORE, "glow", glow=2), bevel=0.01)
    # Step pegs, alternating sides, 0.3 m long, every 0.45 m from 2.2 m up.
    for i in range(7):
        sx = 1 if i % 2 == 0 else -1
        k.box(f"peg{i}", (0.3, 0.05, 0.05), at=(sx * 0.26, 0, 2.2 + i * 0.45),
              mat=steel, bevel=0.01)
    # Cable stubs: four drooping ink cables from the crossarm ends.
    for name, z in (("arm_hi", 7.4), ("arm_lo", 6.3)):
        for sx in (-1, 1):
            k.pipe(f"cab_{name}{sx}", [(sx * 0.68, 0, z), (sx * 1.15, 0, z - 0.12),
                   (sx * 1.62, 0, z - 0.3)], 0.04, mat=ink, verts=10)