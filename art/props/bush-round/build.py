"""Round bush: a toy-box bush of overlapping squashed lumps in two greens.

Seven k.rock blobs (r 0.25 to 0.5, rough 0.15 for a lumpy foliage outline),
each squashed to z 0.85, packed so neighbours overlap by about a third.
The biggest blob is the centre one and reaches the full 0.9 m height;
six smaller blobs push the footprint out to ~1.3 x 1.2 m and break the
silhouette. Grass kind in two greens: light for the centre and front
blobs, dark for the sides and back. Sits on z 0.
"""


def build(k):
    light = k.mat("leaf_light", k.GRASS, "grass", scale=0.5)
    dark = k.mat("leaf_dark", k.GRASS_D, "grass", scale=0.5)

    def blob(name, d, at, mat, seed, detail=2):
        # d = blob diameter; squash z by 0.85; k.rock clamps a flat bottom.
        ob = k.rock(name, (d, d * 0.97, d * 1.12), at=at, mat=mat,
                    seed=seed, rough=0.15, detail=detail)
        ob.scale.z = 0.85
        return ob

    # Centre blob: the biggest (r 0.5), highest, carries the 0.9 m height.
    blob("centre", 1.0, at=(0.0, 0.02, 0.42), mat=light, seed=5, detail=3)
    # Front (+Y) pair, overlapping the centre by about a third.
    blob("front_l", 0.62, at=(-0.36, 0.32, 0.24), mat=dark, seed=11, detail=3)
    blob("front_r", 0.58, at=(0.36, 0.30, 0.23), mat=light, seed=17, detail=3)
    # Side blobs.
    blob("side_l", 0.56, at=(-0.38, -0.06, 0.21), mat=dark, seed=23)
    blob("side_r", 0.54, at=(0.38, -0.04, 0.20), mat=dark, seed=29)
    # Back blob, low, breaks the rear silhouette.
    blob("back", 0.50, at=(0.02, -0.38, 0.19), mat=light, seed=31)
    # Crown bump tucked into the top of the centre, mostly hidden.
    blob("crown", 0.50, at=(-0.10, 0.08, 0.55), mat=dark, seed=37, detail=3)
