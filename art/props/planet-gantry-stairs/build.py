"""Gantry stairs: metal stairs rising 3 m over 6 m along Y (low end at -Y)
to meet a Gantry walkway, Planet factory group. Eight grate treads of
0.375 m (under the 0.4 m step limit), two sloped stringers on legs, and
chunky rails that follow the slope with purple top bars. Lime hazard stripes
on the first and last tread. Matches planet-gantry.
Written by Claude after Glimmer's round 1 (rails sloped the wrong way).
"""
import math

W, RUN, RISE, N = 2.0, 6.0, 3.0, 8
ANG = math.degrees(math.atan2(RISE, RUN))
LEN = math.hypot(RUN, RISE)


def build(k):
    frame = k.mat("frame", k.PL_METAL_D, "painted", wear=0.3)
    grate = k.mat("grate", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    purple = k.mat("purple", k.PURPLE, "painted", wear=0.2)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")

    step = RISE / N
    depth = RUN / N
    for i in range(N):
        y = -RUN / 2 + (i + 0.5) * depth
        z = (i + 1) * step
        k.box(f"tread{i}", (W - 0.3, depth + 0.02, 0.08), at=(0, y, z - 0.04),
              mat=stripe if i in (0, N - 1) else grate, bevel=0.02)
    for s in (-1, 1):
        x = s * (W / 2 - 0.12)
        # Stringer along the slope, under the tread ends.
        k.box(f"stringer{s}", (0.14, LEN, 0.3), at=(x, 0, RISE / 2 - 0.2), rot=(ANG, 0, 0), mat=frame, bevel=0.03)
        # Legs: a tall pair at the top end and a short pair halfway.
        k.box(f"leg_top{s}", (0.16, 0.16, RISE - 0.1), at=(x, RUN / 2 - 0.2, (RISE - 0.1) / 2), mat=frame, bevel=0.02)
        k.box(f"leg_mid{s}", (0.16, 0.16, RISE / 2 - 0.2), at=(x, 0, (RISE / 2 - 0.2) / 2), mat=frame, bevel=0.02)
        for y in (RUN / 2 - 0.2, 0):
            k.box(f"foot{s}{y}", (0.4, 0.4, 0.08), at=(x, y, 0.04), mat=frame, bevel=0.02)
        # Rail posts every other tread, and the rail and top bar along the slope.
        for i in range(0, N, 2):
            y = -RUN / 2 + (i + 0.5) * depth
            z = (i + 1) * step
            k.box(f"post{s}{i}", (0.08, 0.08, 1.0), at=(s * (W / 2 - 0.06), y, z + 0.5), mat=frame)
        k.box(f"post{s}end", (0.08, 0.08, 1.0), at=(s * (W / 2 - 0.06), RUN / 2 - 0.1, RISE + 0.5), mat=frame)
        k.box(f"midrail{s}", (0.06, LEN, 0.06), at=(s * (W / 2 - 0.06), 0, RISE / 2 + 0.55), rot=(ANG, 0, 0), mat=frame)
        k.box(f"toprail{s}", (0.12, LEN + 0.1, 0.1), at=(s * (W / 2 - 0.06), 0, RISE / 2 + 1.02), rot=(ANG, 0, 0),
              mat=purple, bevel=0.03)
