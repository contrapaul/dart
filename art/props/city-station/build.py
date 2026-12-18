"""Train station: a small local station, 1990s Japanese town style.

Peach render body on a concrete plinth, a red tiled gable roof with the
ridge along X, a deep cream canopy on pillars over the entrance, ticket
windows, a round clock with no numbers, benches, and a teal platform
canopy on steel posts at the back. Front at +Y. Body 15 x 5 m, roof 16 m
across, 7 m to the ridge.
"""

W, D = 15.0, 5.0           # body width (x) and depth (y)
TOP = 5.0                  # top of the walls
EAVE = 0.5                 # roof overhang
PITCH_H = 1.75             # roof rise above the eave base


def build(k):
    wall = k.mat("wall", k.WALL_PEACH, "concrete", colour2="#f0c4a8", wear=0.3)
    trim = k.mat("trim", k.CREAM, "plastic", wear=0.3)
    roof = k.mat("roof", k.ROOF_RED, "rooftile", axis="Y")
    glass = k.mat("glass", k.GLASS, "plastic", rough=0.15)
    base = k.mat("base", k.CONCRETE, "concrete")
    teal = k.mat("teal", k.TEAL, "painted", wear=0.2)
    dark = k.mat("dark", k.INK, "plastic")
    lamp = k.mat("lamp", k.CORE, "glow", glow=2)
    wood = k.mat("wood", k.WOOD, "wood", colour2=k.WOOD_D)

    X, Y = W / 2, D / 2
    k.box("plinth", (W + 0.4, D + 0.4, 0.35), at=(0, 0, 0.175), mat=base, bevel=0.03)
    walls = k.box("walls", (W, D, TOP - 0.35), at=(0, 0, 0.35 + (TOP - 0.35) / 2), mat=wall, bevel=0.05)
    k.box("fascia", (W + 0.12, D + 0.12, 0.25), at=(0, 0, TOP - 0.12), mat=trim, bevel=0.03)

    # Gable roof: ridge along X, slopes facing front and back, gables at +/-X.
    rx, ry = X + EAVE, Y + EAVE
    k.prism("roof", [(-ry, 0), (ry, 0), (ry, 0.15), (0, 0.15 + PITCH_H), (-ry, 0.15)],
            2 * rx, at=(0, 0, TOP), rot=(0, 0, 90), mat=roof)
    peak = TOP + 0.15 + PITCH_H
    k.box("ridge_cap", (2 * rx - 0.2, 0.3, 0.16), at=(0, 0, peak - 0.02), mat=roof, bevel=0.05)

    # Front entrance canopy: a slab on four pillars, over the recessed doors.
    k.box("canopy", (10.5, 1.6, 0.2), at=(0, 3.1, 3.6), mat=trim, bevel=0.04)
    k.box("canopy_fascia", (10.7, 0.12, 0.34), at=(0, 3.92, 3.55), mat=trim, bevel=0.03)
    for s in (-1, 1):
        k.cyl(f"pillar{s}", 0.17, 3.3, at=(s * 4.6, 3.6, 1.65), mat=trim, verts=14)
        k.box(f"pillar_foot{s}", (0.44, 0.44, 0.18), at=(s * 4.6, 3.6, 0.09), mat=base, bevel=0.02)

    # Entrance: recessed doors, no sill across the floor of the opening.
    k.cut(walls, k.box("entry_cut", (3.4, 0.7, 3.4), at=(0, Y, 0.35 + 1.7)))
    k.box("door_glass", (3.2, 0.06, 3.3), at=(0, Y - 0.2, 0.35 + 1.65), mat=glass)
    k.box("door_mull", (0.1, 0.08, 3.3), at=(0, Y - 0.16, 0.35 + 1.65), mat=trim)
    for s in (-1, 1):
        k.box(f"door_jamb{s}", (0.12, 0.14, 3.4), at=(s * 1.76, Y - 0.05, 0.35 + 1.7), mat=trim, bevel=0.02)
    k.box("door_head", (3.7, 0.14, 0.14), at=(0, Y - 0.05, 0.35 + 3.45), mat=trim, bevel=0.02)
    k.box("step", (4.0, 0.6, 0.2), at=(0, Y + 0.5, 0.1), mat=base, bevel=0.03)
    for s in (-1, 1):
        k.box(f"entry_lamp{s}", (0.2, 0.12, 0.26), at=(s * 2.3, Y + 0.06, 3.0), mat=lamp, bevel=0.03)

    # Ticket windows on either side of the entrance, recessed with frames.
    for s in (-1, 1):
        n = f"tw{s}"
        k.cut(walls, k.box(f"{n}_cut", (1.8, 0.5, 1.3), at=(s * 4.8, Y, 2.2)))
        k.box(f"{n}_glass", (1.7, 0.05, 1.2), at=(s * 4.8, Y - 0.18, 2.2), mat=glass)
        k.box(f"{n}_mull", (0.08, 0.06, 1.2), at=(s * 4.8, Y - 0.14, 2.2), mat=trim)
        k.box(f"{n}_head", (2.0, 0.12, 0.1), at=(s * 4.8, Y + 0.04, 2.9), mat=trim, bevel=0.02)
        k.box(f"{n}_sill", (2.1, 0.26, 0.1), at=(s * 4.8, Y + 0.08, 1.5), mat=trim, bevel=0.02)
        for j in (-1, 1):
            k.box(f"{n}_jamb{j}", (0.08, 0.1, 1.3), at=(s * 4.8 + j * 0.94, Y + 0.03, 2.2), mat=trim)

    # Round clock with no numbers, above the entrance.
    k.cyl("clock_rim", 0.62, 0.12, at=(0, Y + 0.06, 4.35), rot=(90, 0, 0), mat=dark, verts=20)
    k.cyl("clock_face", 0.54, 0.08, at=(0, Y + 0.12, 4.35), rot=(90, 0, 0), mat=trim, verts=20)
    k.box("clock_hand_h", (0.06, 0.05, 0.3), at=(0.08, Y + 0.18, 4.42), rot=(0, 35, 0), mat=dark)
    k.box("clock_hand_m", (0.05, 0.05, 0.44), at=(-0.06, Y + 0.18, 4.5), rot=(0, -25, 0), mat=dark)
    k.cyl("clock_pin", 0.05, 0.1, at=(0, Y + 0.18, 4.35), rot=(90, 0, 0), mat=dark, verts=10)

    # Two benches under the canopy, facing the doors.
    for s in (-1, 1):
        n = f"bench{s}"
        k.box(f"{n}_seat", (1.8, 0.5, 0.1), at=(s * 3.2, 3.3, 0.85), mat=wood, bevel=0.02)
        k.box(f"{n}_back", (1.8, 0.09, 0.5), at=(s * 3.2, 3.52, 1.2), mat=wood, bevel=0.02)
        for j in (-1, 1):
            k.box(f"{n}_leg{j}", (0.1, 0.44, 0.8), at=(s * 3.2 + j * 0.75, 3.3, 0.4), mat=teal)

    # Back: windows, then the platform canopy on steel posts.
    for s in (-1, 1):
        n = f"bw{s}"
        k.cut(walls, k.box(f"{n}_cut", (1.6, 0.5, 1.2), at=(s * 4.0, -Y, 2.2)))
        k.box(f"{n}_glass", (1.5, 0.05, 1.1), at=(s * 4.0, -Y + 0.18, 2.2), mat=glass)
        k.box(f"{n}_mull", (0.08, 0.06, 1.1), at=(s * 4.0, -Y + 0.14, 2.2), mat=trim)
        k.box(f"{n}_head", (1.8, 0.12, 0.1), at=(s * 4.0, -Y - 0.04, 2.85), mat=trim, bevel=0.02)
        k.box(f"{n}_sill", (1.9, 0.26, 0.1), at=(s * 4.0, -Y - 0.08, 1.55), mat=trim, bevel=0.02)
    k.box("platform", (13.0, 1.5, 0.18), at=(0, -3.05, 0.09), mat=base, bevel=0.03)
    k.box("plat_canopy", (13.0, 1.6, 0.16), at=(0, -3.1, 3.7), mat=teal, bevel=0.03)
    k.box("plat_fascia", (13.1, 0.12, 0.3), at=(0, -3.86, 3.65), mat=teal, bevel=0.02)
    for i, x in enumerate((-5.5, -2.0, 2.0, 5.5)):
        k.cyl(f"plat_post{i}", 0.14, 3.62, at=(x, -3.6, 1.81), mat=teal, verts=12)
        k.box(f"plat_foot{i}", (0.4, 0.4, 0.14), at=(x, -3.6, 0.07), mat=base, bevel=0.02)

    # Side windows and gable vents on the +/-X walls, downpipes at the front.
    for s in (-1, 1):
        k.cut(walls, k.box(f"sw{s}_cut", (0.5, 1.4, 1.2), at=(s * X, 0, 2.2)))
        k.box(f"sw{s}_glass", (0.05, 1.3, 1.1), at=(s * X - s * 0.18, 0, 2.2), mat=glass)
        k.box(f"sw{s}_head", (0.12, 1.6, 0.1), at=(s * X + s * 0.04, 0, 2.85), mat=trim, bevel=0.02)
        k.box(f"sw{s}_sill", (0.26, 1.7, 0.1), at=(s * X + s * 0.08, 0, 1.55), mat=trim, bevel=0.02)
        k.cyl(f"vent{s}", 0.28, 0.16, at=(s * (X + 0.05), 0, 4.3), rot=(0, 90, 0), mat=trim, verts=14)
        k.cyl(f"vent_cap{s}", 0.34, 0.06, at=(s * (X + 0.15), 0, 4.3), rot=(0, 90, 0), mat=dark, verts=14)
        k.pipe(f"pipe{s}", [(s * 7.58, 2.95, 5.05), (s * 7.58, 2.62, 4.7), (s * 7.58, 2.62, 0.35)], 0.06, mat=trim)

    # A round sign on the canopy fascia: teal disc with a cream circle, no letters.
    k.cyl("sign", 0.4, 0.08, at=(0, 4.0, 3.55), rot=(90, 0, 0), mat=teal, verts=18)
    k.cyl("sign_dot", 0.26, 0.06, at=(0, 4.05, 3.55), rot=(90, 0, 0), mat=trim, verts=18)
