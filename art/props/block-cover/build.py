"""Cover block: a chunky concrete block with bevelled edges, chipped corners
and a painted lime band near the top (DART map builder)."""


def build(k):
    W, D, H = 1.6, 0.8, 1.2          # catalogue size
    concrete = k.mat("concrete", k.CONCRETE, "concrete", colour2=k.CONCRETE_D, wear=0.3)
    lime = k.mat("band", k.LIME, "painted", wear=0.2)
    dark = k.mat("skirt", k.CHARCOAL, "concrete", wear=0.3)
    steel = k.mat("socket", k.STEEL_D, "metal")

    # Main body, inset 0.02 per side so the band and skirt sit flush on the
    # catalogue footprint and the bevelled corners stay readable.
    body = k.box("body", (W - 0.04, D - 0.04, H), at=(0, 0, H / 2),
                 mat=concrete, bevel=0.05)

    # Painted lime band near the top and a dark skirt at the bottom, both
    # exactly the catalogue footprint.
    k.box("band", (W, D, 0.14), at=(0, 0, H - 0.13), mat=lime, bevel=0.02)
    k.box("skirt", (W, D, 0.14), at=(0, 0, 0.07), mat=dark, bevel=0.02)

    # Two recessed lifting sockets in the top face: cut a shallow dish, then
    # seat a steel disc a hair below the surface.
    for s in (-1, 1):
        dish = k.cyl(f"dish{s}", 0.085, 0.06, at=(s * 0.45, 0, H), verts=12,
                     mat=concrete)
        k.cut(body, dish)
        k.cyl(f"socket{s}", 0.07, 0.035, at=(s * 0.45, 0, H - 0.02),
              mat=steel, verts=16)

    # Chips on the corners: small rotated boxes bitten out of the body at
    # mid and low height, clear of band and skirt.
    chips = [
        ((0.80, 0.40, 0.85), (15, 20, 45)),    # front right
        ((-0.80, -0.40, 0.55), (30, -10, 20)), # back left
        ((-0.80, 0.40, 0.30), (-20, 25, 60)),  # front left, low
    ]
    for i, (at, rot) in enumerate(chips):
        cutter = k.box(f"chip{i}", (0.16, 0.16, 0.16), at=at, rot=rot,
                       mat=concrete)
        k.cut(body, cutter)
