"""Tree stump: a cut trunk with a lighter domed top and rings, bark sides,
root bumps at the foot. 0.8 x 0.8 x 0.5 m, small class."""


import math


def build(k):
    bark = k.mat("bark", k.WOOD_D, "wood", colour2=k.DIRT_D, scale=0.8, bump=1.2, axis="Z")
    topwood = k.mat("topwood", k.WOOD, "wood", colour2=k.WOOD_D, scale=1.0)
    ring = k.mat("ring", k.DIRT, "plastic", wear=0.3)

    # Trunk body: a lathe with a root flare at the bottom, a slight waist, and
    # a flat cut top at z 0.47. Radius 0.33 at the foot, 0.28 at the waist.
    k.lathe("body",
            [(0.0, 0.0), (0.33, 0.0), (0.32, 0.05), (0.29, 0.18), (0.28, 0.32),
             (0.295, 0.42), (0.30, 0.47), (0.0, 0.47)],
            mat=bark, verts=16)

    # Top cut: a squashed ball sunk into the body so only the dome shows,
    # lighter wood, rising to about z 0.495.
    k.sphere("top", 0.30, at=(0, 0, 0.435), scale=(1, 1, 0.20), mat=topwood, segments=10)

    # Two growth rings: shallow discs sitting on the dome, darker than the top.
    k.cyl("ring1", 0.17, 0.02, at=(0, 0, 0.487), mat=ring, verts=16)
    k.cyl("ring2", 0.085, 0.018, at=(0, 0, 0.494), mat=ring, verts=16)

    # Root bumps: five squashed balls around the foot, reaching out to r 0.41.
    for i, a in enumerate((30, 100, 170, 245, 320)):
        rad = math.radians(a)
        k.sphere(f"root{i}", 0.12,
                 at=(0.275 * math.cos(rad), 0.275 * math.sin(rad), 0.066),
                 scale=(1.15, 1.15, 0.55), mat=bark, segments=5)

    # Bark ridges: three thin vertical slabs on the sides, standing a little
    # proud of the trunk so the bark is not a blank surface.
    for i, a in enumerate((75, 195, 300)):
        rad = math.radians(a)
        k.box(f"ridge{i}", (0.075, 0.055, 0.24),
              at=(0.285 * math.cos(rad), 0.285 * math.sin(rad), 0.25),
              rot=(0, 0, a), mat=bark, bevel=0.012)
