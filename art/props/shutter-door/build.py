"""Roller shutter door: closed slats between side guide rails, box housing
with an orange cap band on top. 4.0 x 0.4 x 4.0 m, front on +Y."""


def build(k):
    slat = k.mat("slat", k.STEEL, "painted", wear=0.3)
    dark = k.mat("dark", k.STEEL_D, "painted", wear=0.4)
    rail = k.mat("rail", k.STEEL_D, "painted", wear=0.5)
    cap = k.mat("cap", k.ORANGE, "painted")
    bolt = k.mat("bolt", k.STEEL_L, "metal")
    rubber = k.mat("rubber", k.STEEL_D, "rubber")

    # Box housing across the top, slightly narrower than the cap band.
    k.box("housing", (3.9, 0.36, 0.5), at=(0, 0, 3.75), mat=dark, bevel=0.03)
    # Orange cap band on top of the housing, full width and depth.
    k.box("capband", (4.0, 0.4, 0.14), at=(0, 0, 3.93), mat=cap, bevel=0.02)

    # Two side guide rails, full depth, from the floor to the housing.
    for s in (-1, 1):
        k.box(f"rail{s}", (0.18, 0.4, 3.5), at=(s * 1.91, 0, 1.75), mat=rail, bevel=0.02)
        # Rivet heads on the front (+Y) face of each rail, flush at y 0.20.
        for z in (0.5, 1.5, 2.5, 3.2):
            k.cyl(f"rivet{s}_{z:.1f}", 0.025, 0.03, at=(s * 1.91, 0.185, z),
                  rot=(90, 0, 0), mat=bolt, verts=12)

    # Dark backing panel behind the slats so the gaps read as shadow lines.
    k.box("backing", (3.64, 0.08, 3.40), at=(0, -0.04, 1.80), mat=dark, bevel=0.01)

    # Sixteen slats from z 0.10 to 3.455, 0.02 gaps between them.
    for i in range(16):
        zc = 0.195 + 0.21 * i
        k.box(f"slat{i:02d}", (3.64, 0.12, 0.19), at=(0, 0.06, zc),
              mat=slat, bevel=0.025, segments=1)

    # Rubber bottom seal bar on the floor.
    k.box("seal", (3.64, 0.14, 0.10), at=(0, 0.05, 0.05), mat=rubber, bevel=0.02)

    # Lock plate and grip on the front of the lowest slats.
    k.box("plate", (0.26, 0.05, 0.34), at=(0, 0.145, 1.0), mat=bolt, bevel=0.01)
    k.box("grip", (0.06, 0.04, 0.22), at=(0, 0.17, 1.0), mat=rail, bevel=0.01)
    for s in (-1, 1):
        k.cyl(f"platebolt{s}", 0.02, 0.03, at=(s * 0.09, 0.185, 1.0),
              rot=(90, 0, 0), mat=dark, verts=12)
