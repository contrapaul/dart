"""Rock ramp: plum rock wedge rising from z 0 at -Y to 1.5 m at +Y.

4.0 x 4.0 x 1.5 m, matching the raised platform height. Metal edge
strips run along both top edges, with cross grooves on the slope,
rock slabs on the sides and a purple trim on the high face. Front +Y.
The wedge is 3.7 m wide so the side lumps reach the 4 m edge (Claude, after
Glimmer round 2).
"""

import math

W, D, H = 4.0, 4.0, 1.5
ANG = math.degrees(math.atan2(H, D))  # slope angle, about 20.6 deg
LEN = math.hypot(D, H)                # slope length, about 4.27 m
# Unit vector along the slope (from -Y toe to +Y top) and its normal.
SY, SZ = D / LEN, H / LEN
NY, NZ = -H / LEN, D / LEN


def _slope_at(t, lift):
    """Point on the slope at fraction t from toe, lifted by lift along normal."""
    return (0.0, -D / 2 + t * D + lift * NY, t * H + lift * NZ)


def build(k):
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    rock_dark = k.mat("rock_dark", k.PL_ROCK_D, "rock", colour2=k.PL_ROCK)
    metal = k.mat("metal", k.PL_METAL, "painted", wear=0.3)
    trim = k.mat("trim", k.PURPLE, "painted", wear=0.2)

    # Main wedge: bottom at z 0, top face at +Y.
    k.wedge("body", (W - 0.3, D, H), at=(0, 0, H / 2), mat=rock, bevel=0.03)
    # Metal edge strips along both top edges, sitting on the slope.
    for sx in (-1, 1):
        _, y, z = _slope_at(0.5, 0.022)
        k.box(f"edge{sx:+.0f}", (0.16, LEN - 0.18, 0.06), at=(sx * (W / 2 - 0.23), y, z),
              rot=(ANG, 0, 0), mat=metal, bevel=0.03)
    # Cross grooves across the walkable slope.
    for i, t in enumerate((0.2, 0.38, 0.56, 0.74, 0.9)):
        _, y, z = _slope_at(t, 0.015)
        k.box(f"groove{i}", (W - 0.64, 0.14, 0.04), at=(0, y, z), rot=(ANG, 0, 0),
              mat=rock_dark, bevel=0.01)
    # Rocky side faces: lumps set into each side, tops below the slope
    # line at their y (1.5 * (y + 2) / 4), inside x -2 to 2.
    for sx in (-1, 1):
        for j, (y, sy, sz, zc) in enumerate((
                (-1.2, 0.6, 0.30, 0.16), (-0.6, 0.7, 0.62, 0.22),
                (0.0, 0.8, 0.86, 0.37), (0.6, 0.8, 0.96, 0.53),
                (1.4, 0.8, 1.06, 0.77))):
            k.rock(f"side{sx:+.0f}_{j}", (0.3, sy, sz), at=(sx * 1.85, y, zc),
                   mat=rock_dark, seed=j + (1 if sx > 0 else 4), rough=0.3)
    # Darker strata bands across the high (+Y) end face, slightly tilted.
    for j, (z, tilt) in enumerate(((0.45, 4.0), (0.95, -3.0))):
        k.box(f"strata{j}", (3.6, 0.1, 0.28), at=(0, 1.99, z),
              rot=(tilt, 0, 0), mat=rock_dark, bevel=0.02)
    # Purple trim on the high (+Y) face.
    k.box("top_trim", (W - 0.4, 0.1, 0.14), at=(0, 1.99, H - 0.1), mat=trim, bevel=0.03)
