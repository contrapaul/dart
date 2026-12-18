"""Metal barrel: steel drum with flat raised rolling hoops, chime rims, a recessed lid and a cream band."""


def build(k):
    # Body: lathed drum, bulge to r 0.27, top edge at z 0.84, closed.
    body = k.mat("body", k.ORANGE, "painted", wear=0.4)
    hoop_mat = k.mat("hoop", k.ORANGE_D, "painted", wear=0.3)
    band = k.mat("band", k.CREAM, "painted", wear=0.4)
    chime = k.mat("chime", k.ORANGE_D, "painted")
    lid_mat = k.mat("lid", k.ORANGE, "painted")
    steel_d = k.mat("steel_d", k.STEEL_D, "metal", wear=0.4)
    profile = [
        (0.0, 0.0), (0.26, 0.0), (0.27, 0.10),
        (0.27, 0.72), (0.26, 0.80), (0.26, 0.84), (0.0, 0.84),
    ]
    k.lathe("body", profile, at=(0, 0, 0), mat=body, verts=24)
    # Two rolling hoops: flat raised bands, r 0.03 larger than the body (0.27) there, 0.05 tall.
    k.cyl("hoop_lo", 0.30, 0.05, at=(0, 0, 0.28), mat=hoop_mat, verts=24)
    k.cyl("hoop_hi", 0.30, 0.05, at=(0, 0, 0.62), mat=hoop_mat, verts=24)
    # Cream band between the hoops.
    k.cyl("band", 0.275, 0.16, at=(0, 0, 0.45), mat=band, verts=24)
    # Top chime rim: raised ring, outer 0.27 (proud of the 0.26 body wall), z 0.82-0.88.
    k.tube("chime_top", 0.27, 0.235, 0.06, at=(0, 0, 0.85), mat=chime, verts=24)
    # Recessed lid: single clean disc, top at z 0.86 (0.02 below the rim top 0.88),
    # sunk 0.01 into the body top so no face is coplanar with another.
    k.cyl("lid", 0.225, 0.03, at=(0, 0, 0.845), mat=lid_mat, verts=24)
    # Screw bung near the front edge of the lid, smaller vent cap on the opposite side;
    # both sunk into the lid so their bases are not coplanar with the lid top.
    k.cyl("bung", 0.03, 0.025, at=(0, 0.15, 0.8625), mat=steel_d, verts=16)
    k.cyl("vent", 0.02, 0.02, at=(0, -0.15, 0.86), mat=steel_d, verts=16)
    # Bottom chime rim: ring proud of the body, z 0-0.05.
    k.tube("chime_bot", 0.28, 0.25, 0.05, at=(0, 0, 0.025), mat=chime, verts=24)
