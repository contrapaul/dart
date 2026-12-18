"""Bollard: a round street bollard on a concrete foot, teal post with two
reflective orange bands, a domed orange cap, and a small trim panel on the
front (+Y). Street family: concrete foot, teal painted metal, orange accents."""


def build(k):
    base = k.mat("base", k.CONCRETE, "concrete")
    post = k.mat("post", k.TEAL, "painted")
    trim = k.mat("trim", k.TEAL_D, "painted")
    band = k.mat("band", k.ORANGE, "painted", wear=0.3)
    bolt = k.mat("bolt", k.STEEL, "metal")

    # Concrete foot, bottom at z 0, top at z 0.10. Diameter 0.30 = catalogue size.
    k.cyl("foot", 0.15, 0.10, at=(0, 0, 0.05), mat=base, verts=16, bevel=0.02)

    # Four anchor bolts on the foot top, outside the collar, on a circle of
    # radius 0.133 (inner edge 0.118 clears the collar at r 0.115).
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"bolt{sx}{sy}", 0.015, 0.03, at=(sx * 0.094, sy * 0.094, 0.112),
                  mat=bolt, verts=8)

    # Trim collar where the post meets the foot.
    k.cyl("collar_low", 0.115, 0.05, at=(0, 0, 0.125), mat=trim, verts=16, bevel=0.01)

    # The post: a gentle taper, r 0.105 at z 0.10 down to r 0.090 at z 0.78.
    post_profile = [
        (0.0, 0.0), (0.105, 0.0), (0.103, 0.10), (0.099, 0.32),
        (0.095, 0.50), (0.092, 0.62), (0.090, 0.68), (0.0, 0.68),
    ]
    k.lathe("post", post_profile, at=(0, 0, 0.10), mat=post, verts=16)

    # Two reflective orange bands, standing slightly proud of the post.
    k.cyl("band_low", 0.118, 0.055, at=(0, 0, 0.42), mat=band, verts=16, bevel=0.01)
    k.cyl("band_high", 0.114, 0.055, at=(0, 0, 0.60), mat=band, verts=16, bevel=0.01)

    # Trim collar under the cap.
    k.cyl("collar_high", 0.105, 0.04, at=(0, 0, 0.76), mat=trim, verts=16, bevel=0.01)

    # Domed orange cap, z 0.78 to z 0.90 (total height = catalogue size).
    dome_profile = [
        (0.0, 0.0), (0.094, 0.0), (0.092, 0.03), (0.078, 0.075),
        (0.05, 0.108), (0.0, 0.12),
    ]
    k.lathe("dome", dome_profile, at=(0, 0, 0.78), mat=band, verts=16)

    # Small access panel on the front (+Y) of the post between the bands.
    k.box("panel", (0.10, 0.02, 0.12), at=(0, 0.093, 0.51), mat=trim, bevel=0.006)