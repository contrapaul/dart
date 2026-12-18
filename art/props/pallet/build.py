"""Pallet: a wooden shipping pallet, 1.2 x 1.0 x 0.15.

Layers from the ground up: three bottom skid boards (along Y), three
runner boards (along Y) resting on them, and five deck boards (along X)
on top. Total height 0.025 + 0.10 + 0.025 = 0.15 m.
"""


def build(k):
    deck_mat = k.mat("wood-deck", k.WOOD, "wood", colour2=k.WOOD_D, wear=0.3)
    frame_mat = k.mat("wood-frame", k.WOOD_D, "wood", colour2=k.INK, wear=0.4, axis="Y")

    T = 0.025          # board thickness
    RUN = 0.10         # runner height
    xs = (-0.53, 0.0, 0.53)

    # Bottom boards: three skids along Y, resting on z 0.
    for i, x in enumerate(xs):
        k.box(f"bottom{i}", (0.14, 1.0, T), at=(x, 0, T / 2), mat=frame_mat, bevel=0.008)

    # Runners: three boards along Y, sitting on the skids.
    for i, x in enumerate(xs):
        k.box(f"runner{i}", (0.14, 1.0, RUN), at=(x, 0, T + RUN / 2), mat=frame_mat, bevel=0.008)

    # Top boards: five deck boards along X, resting on the runners.
    ys = (-0.43, -0.215, 0.0, 0.215, 0.43)
    for i, y in enumerate(ys):
        k.box(f"deck{i}", (1.2, 0.14, T), at=(0, y, T + RUN + T / 2), mat=deck_mat, bevel=0.008)
