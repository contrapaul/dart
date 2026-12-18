"""Lockers: a row of four tall lockers, alternating purple and teal doors."""


def build(k):
    # Catalogue size 1.8 x 0.5 x 1.9 m; front faces +Y.
    carcass = k.mat("carcass", k.CHARCOAL, "painted")
    door_p = k.mat("door_purple", k.PURPLE, "plastic")
    door_t = k.mat("door_teal", k.TEAL, "plastic")
    door_pd = k.mat("door_purple_d", k.PURPLE_D, "plastic")
    door_td = k.mat("door_teal_d", k.TEAL_D, "plastic")
    ink = k.mat("ink", k.INK, "plastic")
    cap = k.mat("cap", k.ORANGE, "painted")

    # Plinth, carcass and cap (total height 1.9 m).
    k.box("plinth", (1.8, 0.46, 0.12), at=(0, -0.02, 0.06), mat=carcass, bevel=0.02)
    k.box("carcass", (1.8, 0.42, 1.68), at=(0, -0.02, 0.12 + 0.84), mat=carcass, bevel=0.02)
    k.box("cap", (1.86, 0.52, 0.1), at=(0, -0.02, 1.85), mat=cap, bevel=0.03)

    # Four doors: centres 0.45 m apart, each 0.42 wide, standing on the plinth.
    xs = (-0.675, -0.225, 0.225, 0.675)
    for i, x in enumerate(xs):
        dark = (door_pd, door_td)[i % 2]
        door = (door_p, door_t)[i % 2]
        k.box(f"door{i}", (0.42, 0.05, 1.62), at=(x, 0.215, 0.14 + 0.81),
              mat=door, bevel=0.02)
        # Darker inset-look panel on the door face.
        k.box(f"panel{i}", (0.32, 0.015, 1.42), at=(x, 0.2425, 0.14 + 0.81),
              mat=dark, bevel=0.005)
        # Two vent slots near the top of each door.
        for j, z in enumerate((1.55, 1.44)):
            k.box(f"vent{i}{j}", (0.24, 0.012, 0.035), at=(x, 0.244, z),
                  mat=ink, bevel=0)
        # Handle on the right edge of each door.
        k.box(f"handle{i}", (0.035, 0.035, 0.2), at=(x + 0.15, 0.24, 1.0),
              mat=ink, bevel=0.008)
