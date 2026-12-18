"""Small crate: a toy crate with a thick frame on every edge (Paul's E02 look)."""


def build(k):
    S = 0.8          # outer size
    F = 0.09         # frame thickness
    panel = k.mat("panel", k.ORANGE, "plastic")
    frame = k.mat("frame", k.ORANGE_D, "plastic", wear=0.5)
    # The inner block, a little smaller so the panels sit recessed.
    k.box("core", (S - 0.04, S - 0.04, S - 0.04), at=(0, 0, S / 2), mat=panel, bevel=0.01)
    # Twelve frame bars, one along each edge.
    h = S / 2 - F / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"post{sx}{sy}", (F, F, S), at=(sx * h, sy * h, S / 2), mat=frame, bevel=0.02)
    for z in (F / 2, S - F / 2):
        for s in (-1, 1):
            k.box(f"rx{s}{z:.2f}", (S, F, F), at=(0, s * h, z), mat=frame, bevel=0.02)
            k.box(f"ry{s}{z:.2f}", (F, S, F), at=(s * h, 0, z), mat=frame, bevel=0.02)
    # A diagonal brace on the front and back panels.
    for s in (-1, 1):
        k.box(f"brace{s}", (S * 1.1, 0.05, 0.08), at=(0, s * (S / 2 - 0.035), S / 2), rot=(0, 45, 0), mat=frame, bevel=0.01)
