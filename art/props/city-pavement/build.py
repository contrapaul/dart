"""Pavement: a 4 by 4 m slab of square paving tiles, a tactile tile strip and
a raised kerb along the front edge (+Y), with a teal trim band, a manhole
cover and a drain grate. Modular piece, bottom at z 0, top at z 0.25."""


def build(k):
    slab_mat = k.mat("slab", k.CONCRETE, "tiles", colour2=k.CONCRETE_D)
    kerb_mat = k.mat("kerb", k.CONCRETE_L, "concrete")
    trim_mat = k.mat("trim", k.TEAL, "painted")
    tactile_mat = k.mat("tactile", k.SAND, "tiles", colour2=k.DIRT, scale=2.0)
    steel_mat = k.mat("steel", k.STEEL_D, "metal")

    # Main slab, 4 by 4, top at z 0.18.
    k.box("slab", (4, 4, 0.18), at=(0, 0, 0.09), mat=slab_mat, bevel=0.02)

    # Raised kerb along the front edge (+Y), full width, top at z 0.25.
    k.box("kerb", (4, 0.32, 0.25), at=(0, 1.81, 0.125), mat=kerb_mat, bevel=0.02)

    # Teal trim band filling the last 3 cm of the kerb face, flush at y 2.00.
    k.box("kerb_trim", (3.96, 0.03, 0.09), at=(0, 1.985, 0.13), mat=trim_mat, bevel=0.008)

    # Tactile tile strip, raised 2 cm above the slab, running parallel to the kerb.
    k.box("tactile", (3.96, 0.30, 0.04), at=(0, 1.42, 0.20), mat=tactile_mat, bevel=0.008)

    # Manhole cover, flat disc set into the slab.
    k.cyl("manhole", 0.30, 0.025, at=(-1.1, -0.9, 0.19), mat=steel_mat, verts=16, bevel=0.006)
    k.cyl("manhole_ring", 0.20, 0.03, at=(-1.1, -0.9, 0.192), mat=steel_mat, verts=16, bevel=0.005)

    # Drain grate on the slab, clear of the tactile strip.
    k.box("grate", (0.45, 0.28, 0.03), at=(1.3, 0.85, 0.19), mat=steel_mat, bevel=0.006)
    for i in range(4):
        k.box(f"grate_bar{i}", (0.05, 0.24, 0.035), at=(1.15 + i * 0.10, 0.85, 0.192),
              mat=steel_mat, bevel=0.004)
