"""Control console: a chunky sloped desk with rows of buttons, two glowing
screens and two levers. Front (operator side) faces +Y."""
import math


def build(k):
    body = k.mat("body", k.TEAL_D, "painted", wear=0.3)
    trim = k.mat("trim", k.STEEL, "metal")
    accent = k.mat("accent", k.ORANGE, "plastic", wear=0.3)
    screen = k.mat("screen", k.SKY, "glow")

    # --- mass: plinth, body, back riser, cap ------------------------------
    k.box("plinth", (1.60, 0.80, 0.14), at=(0, 0, 0.07), mat=trim, bevel=0.03)
    k.box("body", (1.50, 0.72, 0.62), at=(0, 0, 0.45), mat=body, bevel=0.03)
    k.box("riser", (1.50, 0.20, 0.40), at=(0, -0.28, 0.96), mat=body, bevel=0.03)
    k.box("cap", (1.56, 0.26, 0.06), at=(0, -0.28, 1.17), mat=accent, bevel=0.02)

    # --- sloped desk panel: low at the front (+Y), high at the back -------
    A = -28.0                       # panel rotation about X (deg)
    ca, sa = math.cos(math.radians(28)), math.sin(math.radians(28))
    C = (0.0, 0.06, 0.93)           # panel centre

    def P(t, x, s):
        """Point on the panel: t along the slope (back is +t), x across,
        s along the outward normal (panel surface is at s=0.05)."""
        return (x, C[1] - t * ca + s * sa, C[2] + t * sa + s * ca)

    k.box("slope", (1.50, 0.78, 0.10), at=C, rot=(A, 0, 0), mat=body, bevel=0.02)

    # --- two glowing screens, upper slope ---------------------------------
    for sx in (-1, 1):
        k.box(f"sframe{sx}", (0.54, 0.30, 0.05), at=P(0.20, sx * 0.34, 0.055),
              rot=(A, 0, 0), mat=trim, bevel=0.01)
        k.box(f"screen{sx}", (0.46, 0.22, 0.03), at=P(0.20, sx * 0.34, 0.075),
              rot=(A, 0, 0), mat=screen)

    # --- two rows of chunky buttons, lower slope --------------------------
    i = 0
    for t in (-0.05, -0.20):
        for x in (-0.55, -0.33, -0.11, 0.11, 0.33, 0.55):
            i += 1
            k.cyl(f"btn{i}", 0.05, 0.06, at=P(t, x, 0.075), rot=(A, 0, 0),
                  mat=accent, verts=12, bevel=0.008, segments=1)

    # --- two levers, outboard on the slope --------------------------------
    axis = (0.0, math.sin(math.radians(15)), math.cos(math.radians(15)))
    for sx in (-1, 1):
        base = P(-0.28, sx * 0.67, 0.075)
        k.cyl(f"lbase{sx}", 0.07, 0.05, at=base, rot=(A, 0, 0),
              mat=trim, verts=12, bevel=0.01, segments=1)
        k.cyl(f"lshaft{sx}", 0.035, 0.20,
              at=(base[0] + 0.11 * axis[0], base[1] + 0.11 * axis[1], base[2] + 0.11 * axis[2]),
              rot=(-15, 0, 0), mat=trim, verts=12)
        k.sphere(f"knob{sx}", 0.06,
                 at=(base[0] + 0.24 * axis[0], base[1] + 0.24 * axis[1], base[2] + 0.24 * axis[2]),
                 mat=accent, segments=12)

    # --- sides, back and front details ------------------------------------
    for sx in (-1, 1):
        k.box(f"side{sx}", (0.05, 0.55, 0.45), at=(sx * 0.76, 0, 0.45), mat=trim, bevel=0.01)
    for j, z in enumerate((0.85, 0.95, 1.05)):
        k.box(f"vent{j}", (0.90, 0.04, 0.07), at=(0, -0.37, z), mat=trim, bevel=0.01)
    k.box("hatch", (0.50, 0.04, 0.35), at=(0, -0.37, 0.45), mat=trim, bevel=0.01)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.cyl(f"bolt{sx}{sz}", 0.03, 0.03, at=(sx * 0.20, -0.385, 0.45 + sz * 0.13),
                  rot=(90, 0, 0), mat=accent, verts=12)
    k.box("band", (1.50, 0.05, 0.10), at=(0, 0.37, 0.60), mat=trim, bevel=0.01)
