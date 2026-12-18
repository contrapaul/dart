"""Wall corner: an L-shaped corner, two 4 m wall runs meeting at a square
corner column. Same look as wall-4m: panelled concrete core, dark skirting
with a teal cap strip, orange trim band on top, steel pilasters with bolts.
Footprint 4.0 x 4.0 x 4.5 m; the column sits at the +X/+Y corner so the
outer face of the X-run faces +Y (the front)."""


def build(k):
    wall = k.mat("wall", k.CONCRETE, "panel", colour2=k.CONCRETE_D)
    skirt = k.mat("skirt", k.STEEL_D, "painted", wear=0.4)
    cap = k.mat("cap", k.TEAL, "painted")
    trim = k.mat("trim", k.ORANGE, "painted")
    steel = k.mat("steel", k.STEEL, "painted", wear=0.3)
    bolt = k.mat("bolt", k.STEEL_L, "metal")

    # --- Cores (recessed 0.04 inside the bands, like wall-4m) ---
    # Column: 0.8 square at the +X/+Y corner, x/y 1.2 to 2.0.
    k.box("column", (0.72, 0.72, 4.5), at=(1.6, 1.6, 2.25), mat=wall, bevel=0.02)
    # Run A along X: x -2.0 to 1.2, centred on the column's y.
    k.box("runA", (3.2, 0.32, 4.5), at=(-0.4, 1.6, 2.25), mat=wall, bevel=0.02)
    # Run B along Y: y -2.0 to 1.2, centred on the column's x.
    k.box("runB", (0.32, 3.2, 4.5), at=(1.6, -0.4, 2.25), mat=wall, bevel=0.02)

    # --- Bands: skirt, teal cap strip, orange trim, on both runs and column ---
    for name, sx, sy, at in (("A", 3.2, 0.4, (-0.4, 1.6)),
                             ("B", 0.4, 3.2, (1.6, -0.4)),
                             ("C", 0.8, 0.8, (1.6, 1.6))):
        k.box(f"skirt{name}", (sx, sy, 0.5), at=(*at, 0.25), mat=skirt, bevel=0.02)
        k.box(f"capstrip{name}", (sx, sy, 0.08), at=(*at, 0.54), mat=cap, bevel=0.01)
        k.box(f"trim{name}", (sx, sy, 0.3), at=(*at, 4.35), mat=trim, bevel=0.02)

    # --- Pilasters from the cap strip up to the trim band ---
    for t in (-1.9, -0.4, 1.1):
        k.box(f"pilA{t:+.1f}", (0.2, 0.36, 3.62), at=(t, 1.6, 2.39), mat=steel, bevel=0.02)
        k.box(f"pilB{t:+.1f}", (0.36, 0.2, 3.62), at=(1.6, t, 2.39), mat=steel, bevel=0.02)

    # --- Bolt heads on the outer faces, staying inside the 4.0 x 4.0 box ---
    for t in (-1.9, -0.4, 1.1):
        for z in (1.2, 2.4, 3.6):
            k.cyl(f"boltA{t:+.1f}_{z:.1f}", 0.035, 0.06, at=(t, 1.77, z),
                  rot=(90, 0, 0), mat=bolt, verts=12)
            k.cyl(f"boltB{t:+.1f}_{z:.1f}", 0.035, 0.06, at=(1.77, t, z),
                  rot=(0, 90, 0), mat=bolt, verts=12)
    # Bolts on the column's two outer faces (+Y and +X).
    for z in (1.6, 3.2):
        k.cyl(f"boltCy{z:.1f}", 0.035, 0.06, at=(1.6, 1.97, z), rot=(90, 0, 0), mat=bolt, verts=12)
        k.cyl(f"boltCx{z:.1f}", 0.035, 0.06, at=(1.97, 1.6, z), rot=(0, 90, 0), mat=bolt, verts=12)
