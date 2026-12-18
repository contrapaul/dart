"""Tank trap: a giant toy jack: three crossed bars with ball ends,
painted purple with orange balls."""


def build(k):
    # Overall target: 1.4 x 1.4 x 1.1. Centre of the jack at z = 0.55.
    R = 0.14          # ball radius
    B = 0.18          # bar thickness (chunky)
    LX = 1.4 - 2 * R  # bar length between ball centres: 1.12
    CZ = 0.55         # centre height

    purple = k.mat("purple", k.PURPLE, "plastic", wear=0.4)
    orange = k.mat("orange", k.ORANGE, "plastic", wear=0.3)
    dark = k.mat("dark", k.PURPLE_D, "plastic")

    # The three bars, all crossing at (0, 0, CZ).
    k.box("bar-x", (LX, B, B), at=(0, 0, CZ), mat=purple, bevel=0.03)
    k.box("bar-y", (B, LX, B), at=(0, 0, CZ), mat=purple, bevel=0.03)
    k.box("bar-z", (B, B, 1.1 - 2 * R), at=(0, 0, CZ), mat=purple, bevel=0.03)

    # Hub where the bars meet.
    k.box("hub", (0.30, 0.30, 0.30), at=(0, 0, CZ), mat=dark, bevel=0.04, segments=1)

    # Six ball ends, one at each bar tip.
    ends = [
        ((LX / 2, 0, CZ), (0, 90, 0)),   # bar-x tips
        ((-LX / 2, 0, CZ), (0, 90, 0)),
        ((0, LX / 2, CZ), (90, 0, 0)),   # bar-y tips
        ((0, -LX / 2, CZ), (90, 0, 0)),
        ((0, 0, CZ + (1.1 - 2 * R) / 2), (0, 0, 0)),  # bar-z tips
        ((0, 0, CZ - (1.1 - 2 * R) / 2), (0, 0, 0)),
    ]
    for i, (at, rot) in enumerate(ends):
        k.sphere(f"ball{i}", R, at=at, mat=orange, segments=8)
        # Collar where the ball meets the bar, just inside the ball on the bar axis.
        d = 0.09
        sx, sy, sz = at
        if sz != CZ:  # vertical bar
            cat = (0, 0, sz + (-d if sz > CZ else d))
            kro = (0, 0, 0)
        elif sx != 0:  # bar along X
            cat = (sx + (-d if sx > 0 else d), 0, CZ)
            kro = (0, 90, 0)
        else:  # bar along Y
            cat = (0, sy + (-d if sy > 0 else d), CZ)
            kro = (90, 0, 0)
        k.cyl(f"collar{i}", 0.105, 0.09, at=cat, rot=kro, mat=dark, verts=10)
