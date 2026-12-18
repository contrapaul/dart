"""Large crate: thickened frame on every edge, X brace on every side panel, purple."""


def build(k):
    S = 1.4          # outer size
    F = 0.14         # frame thickness
    panel = k.mat("panel", k.PURPLE, "plastic")
    frame = k.mat("frame", k.PURPLE_D, "plastic", wear=0.5)
    accent = k.mat("accent", k.PURPLE_L, "plastic")
    # The inner block, a little smaller so the panels sit recessed.
    k.box("core", (S - 0.04, S - 0.04, S - 0.04), at=(0, 0, S / 2), mat=panel, bevel=0.02)
    # Twelve frame bars, one along each edge.
    h = S / 2 - F / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"post{sx}{sy}", (F, F, S), at=(sx * h, sy * h, S / 2), mat=frame, bevel=0.03)
    for z in (F / 2, S - F / 2):
        for s in (-1, 1):
            k.box(f"rx{s}{z:.2f}", (S, F, F), at=(0, s * h, z), mat=frame, bevel=0.03)
            k.box(f"ry{s}{z:.2f}", (F, S, F), at=(s * h, 0, z), mat=frame, bevel=0.03)
    # An X brace on each of the four side panels.
    L, T, W = 1.5, 0.07, 0.10          # brace length, thickness, strip width
    yb = S / 2 - 0.045                 # brace centre plane, just inside the frame face
    for s in (-1, 1):
        for r in (-45, 45):
            k.box(f"braceY{s}{r}", (L, T, W), at=(0, s * yb, S / 2), rot=(0, r, 0), mat=accent, bevel=0.015)
            k.box(f"braceX{s}{r}", (T, L, W), at=(s * yb, 0, S / 2), rot=(r, 0, 0), mat=accent, bevel=0.015)
    # A chunky rim band around the top edge, standing a little proud.
    rb = S / 2 - 0.08
    for s in (-1, 1):
        k.box(f"rimX{s}", (1.46, 0.18, 0.12), at=(0, s * rb, S - 0.06), mat=accent, bevel=0.02)
        k.box(f"rimY{s}", (0.18, 1.46, 0.12), at=(s * rb, 0, S - 0.06), mat=accent, bevel=0.02)
    # Bolt heads on the rim, two per side.
    for s in (-1, 1):
        for b in (-0.45, 0.45):
            k.cyl(f"boltY{s}{b}", 0.035, 0.03, at=(b, s * (rb + 0.09), S - 0.06), rot=(90, 0, 0), mat=frame, verts=8)
            k.cyl(f"boltX{s}{b}", 0.035, 0.03, at=(s * (rb + 0.09), b, S - 0.06), rot=(0, 90, 0), mat=frame, verts=8)
