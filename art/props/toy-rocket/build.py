"""Giant toy rocket: chunky red body, cream nose cone, three big swept teal fins,
porthole windows and bright bands. Front faces +Y, bottom at z 0.

Revision 2 per REVIEW.md: big swept fins round the base (feet on the floor,
body lifted 0.3 m), a steel nozzle bell hanging between the fins, an orange
band just above the fins, and a round hatch with a frame on the back.

Target size 1.6 x 1.6 x 4.0 metres.
"""
import math


def build(k):
    body = k.mat("body", k.RED, "plastic")
    trim = k.mat("trim", k.CREAM, "plastic")
    teal = k.mat("teal", k.TEAL, "plastic")
    glass = k.mat("glass", "#1d1a2e", "plastic")
    steel = k.mat("steel", k.STEEL, "metal")
    steel_d = k.mat("steel_d", k.STEEL_D, "metal")
    orange = k.mat("orange", k.ORANGE, "plastic")

    R = 0.40          # body radius
    BODY0 = 0.3       # body starts here, fins and nozzle fill below
    TOP = 3.1         # body top, nose cone starts here

    # Main body, a round cylinder standing from z 0.3 up to the nose.
    k.cyl("body", R, TOP - BODY0, at=(0, 0, (BODY0 + TOP) / 2), mat=body, verts=24)

    # Nose cone: frustum from body radius up to a small tip, then a ball cap.
    k.cyl("nose", R, 0.82, at=(0, 0, TOP + 0.41), mat=trim, r2=0.06, verts=24)
    k.sphere("nose-tip", 0.08, at=(0, 0, TOP + 0.82), mat=trim, segments=12)

    # Collar where the nose meets the body.
    k.cyl("collar", R + 0.05, 0.14, at=(0, 0, TOP + 0.05), mat=trim, verts=24, bevel=0.02)

    # Three big swept fins round the base, 120 degrees apart. Each is a prism
    # outline in x (out from the body) and z (up), sunk 0.05 into the body so
    # the join is solid. Feet reach the floor, tip at radius R + 0.60.
    fin_pts = [(0, 0), (0.65, 0), (0.65, 0.35), (0, 1.3)]
    inner_r = R - 0.05
    for i, ang in enumerate((15, 135, 255)):
        a = math.radians(ang)
        k.prism(f"fin{i}", fin_pts, 0.08,
                at=(inner_r * math.cos(a), inner_r * math.sin(a), 0),
                rot=(0, 0, ang), mat=teal, bevel=0.02)

    # Nozzle bell hanging under the body between the fins: a lathe frustum,
    # radius 0.25 at the top to 0.35 at the bottom, 0.3 tall.
    k.lathe("nozzle", [(0, 0.30), (0.25, 0.30), (0.35, 0.0), (0, 0.0)],
            at=(0, 0, 0), mat=steel_d, verts=24)

    # Orange band round the body just above the fins.
    k.cyl("band-orange", R + 0.04, 0.14, at=(0, 0, 1.40), mat=orange, verts=24, bevel=0.02)

    # A teal band higher up for a second bright stripe.
    k.cyl("band-high", R + 0.04, 0.14, at=(0, 0, 2.55), mat=teal, verts=24, bevel=0.02)

    # Front porthole: a steel ring with dark glass, on the +Y side.
    k.torus("port-ring-f", 0.17, 0.045, at=(0, R + 0.01, 1.75), rot=(90, 0, 0), mat=steel)
    k.cyl("port-glass-f", 0.15, 0.1, at=(0, R - 0.01, 1.75), rot=(90, 0, 0), mat=glass, verts=16)

    # Two side portholes, one per side.
    for s in (-1, 1):
        k.torus(f"port-ring{s}", 0.14, 0.04, at=(s * (R + 0.01), 0, 1.75), rot=(0, 90, 0), mat=steel)
        k.cyl(f"port-glass{s}", 0.12, 0.1, at=(s * (R - 0.01), 0, 1.75), rot=(0, 90, 0), mat=glass, verts=16)

    # Round hatch with a frame on the back, replacing the old white panel.
    k.cyl("hatch", 0.19, 0.06, at=(0, -(R + 0.01), 1.80), rot=(90, 0, 0), mat=trim, bevel=0.02)
    k.torus("hatch-frame", 0.22, 0.045, at=(0, -(R + 0.02), 1.80), rot=(90, 0, 0), mat=steel)
    k.cyl("hatch-knob", 0.05, 0.07, at=(0, -(R + 0.05), 1.80), rot=(90, 0, 0), mat=steel, verts=12)

    # A little vent stack on the back too, so the back is not blank.
    k.cyl("vent", 0.09, 0.22, at=(0, -(R - 0.05), 2.90), rot=(90, 0, 0), mat=steel, verts=12, bevel=0.01)
