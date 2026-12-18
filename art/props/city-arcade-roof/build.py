"""Shopping arcade roof: a modular covered shopping street section.

Two rows of steel posts carry a curved sky-glass roof in a teal frame,
with hanging banners and round lanterns. 8 m long along X, 10 m span in
Y, open underneath for walking. Front details are symmetric.
"""

A = 4.7        # half span of the arch (metres)
EAVE = 5.0     # arch height at the ends
RISE = 1.85    # rise from eave to apex
TH = 0.16      # roof shell thickness
PX = (-3.6, -1.8, 0.0, 1.8, 3.6)   # post and rib positions along X


def build(k):
    steel = k.mat("steel", k.STEEL, "metal")
    frame = k.mat("frame", k.TEAL, "painted", wear=0.2)
    glass = k.mat("skyglass", k.SKY, "plastic", rough=0.15)
    base = k.mat("base", k.CONCRETE, "concrete")
    lamp = k.mat("lamp", k.CORE, "glow", glow=2)
    cloth = [k.mat(f"cloth{i}", c, "fabric")
             for i, c in enumerate((k.ORANGE, k.LIME, k.RED, k.PURPLE_L))]

    def arch(off, n=12):
        """Points of the parabola z(y), offset by off, from y=-A to y=+A."""
        pts = []
        for i in range(n + 1):
            y = -A + 2 * A * i / n
            pts.append((y, EAVE + RISE * (1 - (y / A) ** 2) + off))
        return pts

    # The curved glass shell: arch profile extruded along X (rotated prism).
    k.prism("roof", arch(0) + arch(-TH)[::-1], 8.0, rot=(0, 0, 90), mat=glass)

    # Teal frame: arch ribs over each post row, eave beams, ridge cap.
    for x in PX:
        k.pipe(f"rib{x:+.1f}", [(x, y, z + 0.05) for y, z in arch(0, 6)],
               0.09, mat=frame, verts=10)
    for s in (-1, 1):
        k.box(f"eave{s}", (8.2, 0.24, 0.42), at=(0, s * (A + 0.06), EAVE - 0.12),
              mat=frame, bevel=0.03)
    k.box("ridge", (8.2, 0.4, 0.2), at=(0, 0, EAVE + RISE + 0.05), mat=frame, bevel=0.04)

    # Steel posts on concrete feet, in two rows at the Y edges.
    for x in PX:
        for s in (-1, 1):
            k.box(f"post{x:+.1f}{s}", (0.28, 0.28, 5.05), at=(x, s * 4.6, 2.525),
                  mat=steel, bevel=0.02)
            k.box(f"foot{x:+.1f}{s}", (0.55, 0.55, 0.3), at=(x, s * 4.6, 0.15),
                  mat=base, bevel=0.03)

    # Banners hanging under the eaves on both sides, lanterns under the ridge.
    i = 0
    for x in (-2.7, -0.9, 0.9, 2.7):
        for s in (-1, 1):
            k.cyl(f"rod{i}", 0.035, 0.95, at=(x, s * 4.25, 5.22), rot=(0, 90, 0),
                  mat=frame, verts=8)
            k.box(f"banner{i}", (0.8, 0.06, 1.55), at=(x, s * 4.25, 4.44),
                  mat=cloth[i % 4])
            i += 1
    for x in (-2.4, 0.0, 2.4):
        k.cyl(f"cord{x}", 0.03, 1.3, at=(x, 0, 6.3), mat=steel, verts=8)
        k.sphere(f"lantern{x}", 0.26, at=(x, 0, 5.45), mat=lamp,
                 scale=(1, 1, 1.25), segments=12)
