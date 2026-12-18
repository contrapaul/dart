"""Giant bath duck: round lime body, round head, flat orange beak facing +Y."""


def build(k):
    lime = k.mat("duck-lime", k.LIME, "plastic")
    lime_d = k.mat("duck-lime-dark", k.LIME_D, "plastic")
    orange = k.mat("duck-orange", k.ORANGE, "plastic")
    dark = k.mat("duck-dark", k.CHARCOAL, "plastic")

    # Body: a fat squashed ball, bottom resting on z 0.
    k.sphere("body", 0.6, at=(0, -0.2, 0.528), scale=(1.15, 1.08, 0.88), mat=lime, segments=14)
    # Head: round ball on the front top of the body.
    k.sphere("head", 0.36, at=(0, 0.32, 1.14), mat=lime, segments=14)
    # Beak: a flat wide ball poking out of the face toward +Y.
    k.sphere("beak", 0.28, at=(0, 0.72, 1.04), scale=(0.8, 1.05, 0.42), mat=orange, segments=14)
    # Nostrils: two dark dots on top of the beak.
    for s in (-1, 1):
        k.sphere(f"nostril{s}", 0.025, at=(s * 0.05, 0.97, 1.09), mat=dark, segments=8)
    # Eyes: two dark beads on the face.
    for s in (-1, 1):
        k.sphere(f"eye{s}", 0.05, at=(s * 0.16, 0.62, 1.24), mat=dark, segments=8)
    # Wings: flattened dark-lime pads on both sides, slightly proud of the body.
    for s in (-1, 1):
        k.sphere(f"wing{s}", 0.3, at=(s * 0.6, -0.2, 0.6), scale=(0.3, 0.95, 0.6), mat=lime_d, segments=12)
    # Tail: a small cone tilted up and back at the rear.
    k.cyl("tail", 0.13, 0.32, at=(0, -0.58, 0.9), rot=(55, 0, 0), mat=lime_d, r2=0.02, verts=12)
    # Tuft: a little curl on top of the head, tilted back.
    k.cyl("tuft", 0.045, 0.14, at=(0, 0.24, 1.49), rot=(25, 0, 0), mat=lime_d, r2=0.008, verts=8)
    # Feet: two flat orange slabs peeking out from under the belly at the front.
    for s in (-1, 1):
        k.box(f"foot{s}", (0.26, 0.32, 0.09), at=(s * 0.2, 0.1, 0.045), mat=orange, bevel=0.02)
