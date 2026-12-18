"""Bench: a park bench with slatted wooden seat and back on chunky metal side frames.

Target size 1.8 (x) x 0.6 (y) x 0.85 (z) m. Front faces +Y.
Side frames at x = +/-0.86 (0.08 thick, outer edge exactly +/-0.90).
Seat top at 0.50, back slats up to 0.85.
"""


def build(k):
    wood = k.mat("wood", k.WOOD, "wood", colour2=k.WOOD_D, axis="X")
    frame = k.mat("frame", k.TEAL, "painted")
    ink = k.mat("ink", k.INK, "plastic")

    FX = 0.855         # side-frame centre x (outer edge 0.895, bolt heads reach 0.90)
    # --- side frames (one per side) ---
    for sx in (-1, 1):
        x = sx * FX
        k.box(f"foot{sx}", (0.08, 0.56, 0.08), at=(x, 0, 0.04), mat=frame, bevel=0.02)
        k.box(f"leg{sx}", (0.08, 0.08, 0.29), at=(x, 0.24, 0.225), mat=frame, bevel=0.02)
        k.box(f"post{sx}", (0.08, 0.08, 0.77), at=(x, -0.22, 0.465), mat=frame, bevel=0.02)
        k.box(f"seatrail{sx}", (0.08, 0.56, 0.08), at=(x, 0, 0.41), mat=frame, bevel=0.02)
        k.box(f"armpost{sx}", (0.07, 0.07, 0.20), at=(x, 0.20, 0.60), mat=frame, bevel=0.02)
        k.cyl(f"armrail{sx}", 0.035, 0.44, at=(x, -0.02, 0.73), rot=(90, 0, 0), mat=frame, verts=12)
        # bolt caps where the arm rail meets the back post (just proud of the frame face)
        k.cyl(f"bolt{sx}", 0.028, 0.01, at=(sx * 0.895, -0.22, 0.73), rot=(0, 90, 0), mat=ink, verts=12)
    # --- stretchers between the side frames ---
    k.box("stretcher-back", (1.63, 0.07, 0.07), at=(0, -0.22, 0.20), mat=frame, bevel=0.02)
    # --- seat slats (5, resting on the seat rails) ---
    for i, y in enumerate((-0.25, -0.125, 0, 0.125, 0.25)):
        k.box(f"seat{i}", (1.70, 0.10, 0.05), at=(0, y, 0.475), mat=wood, bevel=0.015)
    # --- back slats (3, against the back posts) ---
    for i, z in enumerate((0.565, 0.685, 0.805)):
        k.box(f"back{i}", (1.70, 0.04, 0.09), at=(0, -0.28, z), mat=wood, bevel=0.015)
