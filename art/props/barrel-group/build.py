"""Barrel group: three barrels standing together in a triangle, mixed colours.
Front barrel is the metal style (orange, like barrel-metal), the two behind are
a plastic drum (teal, like barrel-plastic) and a painted purple drum. The bungs
face outward from the group; the front barrel's bung faces +Y."""

import math

# Triangle layout: centres on a circle of radius R, 120 degrees apart, one at
# the front (+Y). Barrels touch: centre distance R*sqrt(3) ~ 0.62 m vs 0.60 m
# outer diameter (hoops), so a small even gap.
R = 0.36
SPOTS = [
    (0.0, R, 0.0),                          # front barrel, bung toward +Y
    (-R * math.sqrt(3) / 2, -R / 2, 120.0), # back left
    (R * math.sqrt(3) / 2, -R / 2, 240.0),  # back right
]


def _metal_barrel(k, p, tag):
    """barrel-metal style: lathed orange body, two rolling hoops, cream band,
    chime rims, recessed lid, bung and vent."""
    cx, cy, rz = p
    body = k.mat(f"{tag}_body", k.ORANGE, "painted", wear=0.4)
    hoop = k.mat(f"{tag}_hoop", k.ORANGE_D, "painted", wear=0.3)
    band = k.mat(f"{tag}_band", k.CREAM, "painted", wear=0.4)
    chime = k.mat(f"{tag}_chime", k.ORANGE_D, "painted")
    lid = k.mat(f"{tag}_lid", k.ORANGE, "painted")
    steel_d = k.mat(f"{tag}_steel", k.STEEL_D, "metal", wear=0.4)
    rot = (0, 0, rz)
    profile = [
        (0.0, 0.0), (0.26, 0.0), (0.27, 0.10),
        (0.27, 0.72), (0.26, 0.80), (0.26, 0.84), (0.0, 0.84),
    ]
    k.lathe(f"{tag}_body", profile, at=(cx, cy, 0), rot=rot, mat=body, verts=24)
    k.cyl(f"{tag}_hoop_lo", 0.30, 0.05, at=(cx, cy, 0.28), rot=rot, mat=hoop, verts=24)
    k.cyl(f"{tag}_hoop_hi", 0.30, 0.05, at=(cx, cy, 0.62), rot=rot, mat=hoop, verts=24)
    k.cyl(f"{tag}_band", 0.275, 0.16, at=(cx, cy, 0.45), rot=rot, mat=band, verts=24)
    k.tube(f"{tag}_chime_top", 0.27, 0.235, 0.06, at=(cx, cy, 0.85), rot=rot, mat=chime, verts=24)
    k.cyl(f"{tag}_lid", 0.225, 0.03, at=(cx, cy, 0.845), rot=rot, mat=lid, verts=24)
    k.cyl(f"{tag}_bung", 0.03, 0.025, at=(cx, cy + 0.15, 0.8625), rot=rot, mat=steel_d, verts=16)
    k.cyl(f"{tag}_vent", 0.02, 0.02, at=(cx, cy - 0.15, 0.86), rot=rot, mat=steel_d, verts=16)
    k.tube(f"{tag}_chime_bot", 0.28, 0.25, 0.05, at=(cx, cy, 0.025), rot=rot, mat=chime, verts=24)


def _plastic_barrel(k, p, tag):
    """barrel-plastic style: teal lathed body, two rounded ribs, cream band,
    knurled screw cap, fill bung and vent."""
    cx, cy, rz = p
    teal = k.mat(f"{tag}_teal", k.TEAL, "plastic", wear=0.15)
    teal_d = k.mat(f"{tag}_teal_d", k.TEAL_D, "plastic", wear=0.3)
    cream = k.mat(f"{tag}_cream", k.CREAM, "plastic", wear=0.2)
    steel = k.mat(f"{tag}_steel", k.STEEL, "metal", wear=0.4)
    rot = (0, 0, rz)
    profile = [
        (0.0, 0.0), (0.24, 0.0), (0.26, 0.05), (0.26, 0.70),
        (0.24, 0.76), (0.16, 0.80), (0.13, 0.82), (0.0, 0.82),
    ]
    k.lathe(f"{tag}_body", profile, at=(cx, cy, 0), rot=rot, mat=teal, verts=16)
    k.torus(f"{tag}_rib_lo", 0.26, 0.03, at=(cx, cy, 0.25), rot=rot, mat=teal_d, major=16, minor=8)
    k.torus(f"{tag}_rib_hi", 0.26, 0.03, at=(cx, cy, 0.55), rot=rot, mat=teal_d, major=16, minor=8)
    k.cyl(f"{tag}_band", 0.265, 0.10, at=(cx, cy, 0.40), rot=rot, mat=cream, verts=16)
    k.tube(f"{tag}_base", 0.28, 0.23, 0.05, at=(cx, cy, 0.025), rot=rot, mat=teal_d, verts=16)
    k.cyl(f"{tag}_cap", 0.14, 0.08, at=(cx, cy, 0.86), rot=rot, mat=teal_d, verts=16, bevel=0.01)
    for i in range(4):
        a = math.radians(rz + i * 90)
        k.box(f"{tag}_ridge{i}", (0.05, 0.04, 0.06),
              at=(cx + 0.15 * math.cos(a), cy + 0.15 * math.sin(a), 0.86),
              rot=(0, 0, rz + i * 90), mat=teal_d)
    k.cyl(f"{tag}_bung", 0.045, 0.045, at=(cx, cy + 0.13, 0.795), rot=rot, mat=steel, verts=12)
    k.cyl(f"{tag}_vent", 0.03, 0.04, at=(cx, cy - 0.13, 0.79), rot=rot, mat=cream, verts=12)


def _purple_barrel(k, p, tag):
    """Painted purple drum: body, two hoops, cream band, chime rims, lid,
    bung and vent, plus a small orange cap accent on the lid."""
    cx, cy, rz = p
    body = k.mat(f"{tag}_body", k.PURPLE, "painted", wear=0.3)
    hoop = k.mat(f"{tag}_hoop", k.PURPLE_D, "painted", wear=0.3)
    band = k.mat(f"{tag}_band", k.CREAM, "painted", wear=0.4)
    chime = k.mat(f"{tag}_chime", k.PURPLE_D, "painted")
    lid = k.mat(f"{tag}_lid", k.PURPLE, "painted")
    steel_d = k.mat(f"{tag}_steel", k.STEEL_D, "metal", wear=0.4)
    accent = k.mat(f"{tag}_accent", k.ORANGE_D, "painted")
    rot = (0, 0, rz)
    profile = [
        (0.0, 0.0), (0.26, 0.0), (0.27, 0.10),
        (0.27, 0.72), (0.26, 0.80), (0.26, 0.84), (0.0, 0.84),
    ]
    k.lathe(f"{tag}_body", profile, at=(cx, cy, 0), rot=rot, mat=body, verts=24)
    k.cyl(f"{tag}_hoop_lo", 0.30, 0.05, at=(cx, cy, 0.28), rot=rot, mat=hoop, verts=24)
    k.cyl(f"{tag}_hoop_hi", 0.30, 0.05, at=(cx, cy, 0.62), rot=rot, mat=hoop, verts=24)
    k.cyl(f"{tag}_band", 0.275, 0.16, at=(cx, cy, 0.45), rot=rot, mat=band, verts=24)
    k.tube(f"{tag}_chime_top", 0.27, 0.235, 0.06, at=(cx, cy, 0.85), rot=rot, mat=chime, verts=24)
    k.cyl(f"{tag}_lid", 0.225, 0.03, at=(cx, cy, 0.845), rot=rot, mat=lid, verts=24)
    k.cyl(f"{tag}_bung", 0.03, 0.025, at=(cx, cy + 0.15, 0.8625), rot=rot, mat=steel_d, verts=16)
    k.cyl(f"{tag}_vent", 0.02, 0.02, at=(cx, cy - 0.15, 0.86), rot=rot, mat=steel_d, verts=16)
    k.cyl(f"{tag}_cap", 0.05, 0.03, at=(cx, cy, 0.865), rot=rot, mat=accent, verts=12)
    k.tube(f"{tag}_chime_bot", 0.28, 0.25, 0.05, at=(cx, cy, 0.025), rot=rot, mat=chime, verts=24)


def build(k):
    _metal_barrel(k, SPOTS[0], "mA")
    _plastic_barrel(k, SPOTS[1], "mB")
    _purple_barrel(k, SPOTS[2], "mC")
