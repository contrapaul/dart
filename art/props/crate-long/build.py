"""Long crate: thick frame on every edge, plank lines on the panels, lime."""


def build(k):
    X, Y, Z = 2.0, 0.9, 0.9   # outer size
    F = 0.12                  # frame thickness
    panel = k.mat("panel", k.LIME, "plastic")
    frame = k.mat("frame", k.LIME_D, "plastic", wear=0.4)
    accent = k.mat("accent", k.LIME_L, "plastic")
    # The core, a little smaller so the panels sit recessed.
    k.box("core", (X - 0.04, Y - 0.04, Z - 0.04), at=(0, 0, Z / 2), mat=panel, bevel=0.01)
    # Twelve frame bars, one along each edge.
    hx, hy = X / 2 - F / 2, Y / 2 - F / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"post{sx}{sy}", (F, F, Z), at=(sx * hx, sy * hy, Z / 2), mat=frame, bevel=0.03)
    for z in (F / 2, Z - F / 2):
        for s in (-1, 1):
            k.box(f"rx{s}{z:.2f}", (X, F, F), at=(0, s * hy, z), mat=frame, bevel=0.03)
            k.box(f"ry{s}{z:.2f}", (F, Y, F), at=(s * hx, 0, z), mat=frame, bevel=0.03)
    # Plank lines: shallow grooves along X on each long side and the top.
    # Thin dark boxes, 0.015 across, 0.005 proud of the panel face.
    gw = 0.015   # groove width across
    gp = 0.005   # how far it stands proud
    gl = 1.7     # groove length along X
    for s in (-1, 1):  # front and back panels
        for i, zc in enumerate((0.235, 0.45, 0.665)):
            k.box(f"groove{'' if s > 0 else 'b'}{i}", (gl, gp, gw),
                  at=(0, s * (Y / 2 - 0.02 + gp / 2), zc), mat=frame, bevel=0)
    for i, yc in enumerate((-0.165, 0.0, 0.165)):  # top panel
        k.box(f"groovet{i}", (gl, gw, gp),
              at=(0, yc, Z - 0.02 + gp / 2), mat=frame, bevel=0)
    # Bolt heads on the front and back faces of the four corner posts.
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in (0.25, 0.65):
                k.cyl(f"bolt{sx}{sy}{z:.2f}", 0.035, 0.03,
                      at=(sx * hx, sy * (hy + F / 2 - 0.01), z),
                      rot=(90, 0, 0), mat=accent, verts=8)
