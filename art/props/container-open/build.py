"""Open container: the approved shipping container with its +X end doors
swung open about 100 degrees, standing out from the end. The body is hollow
(walls 0.1 m) with a plank deck the player walks in on at z 0.1. The -X end
is closed and ribbed like the approved container.

Body envelope: x +/-3.0, y +/-1.20, z 0..2.60 (6.0 x 2.4 x 2.6 m);
the open doors stand proud of the +X end (review: that may make it wider).

Parts plan (centre, size):
  core      (0, 0, 1.28)            6.0 x 2.24 x 2.56  purple body, hollowed
  cavity    cut (0.075, 0, 1.205)   5.95 x 2.04 x 2.51 (x -2.9..3.05, z -0.05..2.46)
  deck      (0.05, 0, 0.05)         5.9 x 2.04 x 0.1   wood planks, top z 0.1
  cast x8   (+/-2.91, +/-1.11, 0.09/2.51) 0.18 cubes  corner castings
  rail x4   (0, +/-1.16, 0.06/2.54) 6.0 x 0.08 x 0.12  side rails
  rib x38   (i*0.3, +/-1.12, 1.3)   0.12 x 0.08 x 2.4  corrugation, i -9..9
  roof x5   (-2.4..2.4, 0, 2.58)    0.12 x 2.24 x 0.04 roof ribs
  back x5   (-2.96, -0.8..0.8, 1.3) 0.08 x 0.12 x 2.4  closed-end strips
  door x2   leaf 0.06 x 0.98 x 2.36, hinged at (3.0, +/-1.0), swung 100 deg
  bar x4    r 0.03 h 2.3 lock bars, rotated with their door
  lever x4  0.05 x 0.24 x 0.06 handle levers, rotated with their door
  hinge x4  r 0.04 h 0.26 at (2.96, +/-1.005, 0.65/1.85) on the jambs
"""
import math


def _swing_pt(at, hinge, deg):
    """Rotate a closed-door point about the hinge (Z axis) by deg."""
    a = math.radians(deg)
    dx, dy = at[0] - hinge[0], at[1] - hinge[1]
    return (hinge[0] + dx * math.cos(a) - dy * math.sin(a),
            hinge[1] + dx * math.sin(a) + dy * math.cos(a),
            at[2])


def build(k):
    body = k.mat("body", k.PURPLE, "painted", axis="X")
    trim = k.mat("trim", k.PURPLE_D, "painted", axis="X", wear=0.4)
    steel = k.mat("steel", k.STEEL, "metal", axis="Z")
    cast = k.mat("casting", k.STEEL_D, "painted", wear=0.5)
    deck = k.mat("deck", k.WOOD, "wood", colour2=k.WOOD_D, axis="X")

    # Core box, hollowed out: interior cavity x -2.9..3.05 (open at +X,
    # 0.1 wall left at -X), y +/-1.02 (0.1 walls), z 0..2.46 (cut through
    # the bottom, the deck fills it).
    core = k.box("core", (6.0, 2.24, 2.56), at=(0, 0, 1.28), mat=body, bevel=0.03)
    k.cut(core, k.box("cavity", (5.95, 2.04, 2.51), at=(0.075, 0, 1.205), mat=body))

    # Plank deck the player walks in on, top at z 0.1.
    k.box("deck", (5.9, 2.04, 0.1), at=(0.05, 0, 0.05), mat=deck, bevel=0.01)

    # Eight corner castings, 0.18 m cubes flush with the outer faces.
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in (0.09, 2.51):
                k.box(f"cast{sx}{sy}{z:.2f}", (0.18, 0.18, 0.18),
                      at=(sx * 2.91, sy * 1.11, z), mat=cast,
                      bevel=0.02, segments=1)

    # Top and bottom side rails on both long sides, full length.
    for sy in (-1, 1):
        for z in (0.06, 2.54):
            k.box(f"rail{sy}{z:.2f}", (6.0, 0.08, 0.12),
                  at=(0, sy * 1.16, z), mat=trim, bevel=0.02, segments=1)

    # Corrugation: vertical ribs on both long sides, every 0.3 m along X.
    for sy in (-1, 1):
        for i in range(-9, 10):
            k.box(f"rib{sy}{i}", (0.12, 0.08, 2.4),
                  at=(i * 0.3, sy * 1.12, 1.3), mat=trim,
                  bevel=0.02, segments=1)

    # Five low ribs across the roof.
    for i in (-2.4, -1.2, 0.0, 1.2, 2.4):
        k.box(f"roof{i}", (0.12, 2.24, 0.04), at=(i, 0, 2.58),
              mat=trim, bevel=0.01, segments=1)

    # Closed end (-X): plain ribbed wall, five vertical strips flush with
    # the end, like the approved container.
    for y in (-0.8, -0.4, 0.0, 0.4, 0.8):
        k.box(f"back{y}", (0.08, 0.12, 2.4), at=(-2.96, y, 1.3),
              mat=trim, bevel=0.02, segments=1)

    # Open doors (+X): one leaf per side, hinged on the corner post at
    # (3.0, +/-1.0), swung open 100 degrees so each stands out from the
    # end. Closed leaf centres were (2.97, +/-0.51, 1.3); lock bars and
    # levers ride along with their leaf.
    for sy in (-1, 1):
        deg = sy * 100
        hinge = (3.0, sy * 1.0, 0)
        k.box(f"door{sy}", (0.06, 0.98, 2.36),
              at=_swing_pt((2.97, sy * 0.51, 1.3), hinge, deg),
              rot=(0, 0, deg), mat=body, bevel=0.02, segments=1)
        for yb in (0.27, 0.75):
            k.cyl(f"bar{sy}{yb:.2f}", 0.03, 2.3,
                  at=_swing_pt((2.97, sy * yb, 1.3), hinge, deg),
                  mat=steel, verts=12, bevel=0.01, segments=1)
            k.box(f"lever{sy}{yb:.2f}", (0.05, 0.24, 0.06),
                  at=_swing_pt((2.975, sy * (yb + 0.12), 1.1), hinge, deg),
                  rot=(0, 0, deg), mat=steel, bevel=0.01, segments=1)
        # Hinges stay on the jamb at the door end.
        for z in (0.65, 1.85):
            k.cyl(f"hinge{sy}{z:.2f}", 0.04, 0.26, at=(2.96, sy * 1.005, z),
                  mat=cast, verts=12)
