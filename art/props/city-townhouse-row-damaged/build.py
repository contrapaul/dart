"""Row houses, damaged: the middle house front is broken open, its roof
sags, the neighbours have broken windows, rubble lies on the step.

Built on the pristine city-townhouse-row with k.base. Foam growths fill
the hole and spill through the roof; purple foam with a few lime bubbles.
"""
import math


def build(k):
    p = k.base("city-townhouse-row")
    foam = k.mat("foam", k.PURPLE, "foam")
    foam_lime = k.mat("foam_lime", k.LIME, "foam")

    # The middle house front is broken open: a big jagged hole through
    # both floors, through the band, and a bite out of the fascia.
    k.cut(p["b_walls"], k.rock("hole_cut", (2.6, 2.0, 3.6), at=(0.0, 2.8, 2.5), seed=3, rough=0.45, detail=2))
    k.cut(p["b_band"], k.rock("band_cut", (2.6, 1.4, 0.9), at=(0.0, 2.8, 3.25), seed=5, rough=0.4, detail=2))
    k.cut(p["b_fascia"], k.rock("fascia_cut", (2.4, 1.4, 0.9), at=(0.8, 2.7, 5.3), seed=8, rough=0.4, detail=2))

    # The roof: a hole cut where the foam spills out, then the whole roof
    # sags toward +X. The ridge follows the sag.
    k.cut(p["b_roof"], k.rock("roof_cut", (2.4, 2.6, 2.0), at=(0.5, 1.2, 6.2), seed=7, rough=0.4, detail=2))
    p["b_roof"].rotation_euler = (0, math.radians(5), 0)
    p["b_roof"].location.z -= 0.2
    p["b_ridge"].rotation_euler = (0, math.radians(5), 0)
    p["b_ridge"].location = (0.13, 0, 6.69)
    # The gutter torn loose, hanging from the eave.
    k.drop(p["b_gutter"])
    k.cyl("gutter_hang", 0.07, 3.6, at=(1.4, 3.25, 4.4), rot=(0, 68, 0), mat="trim", verts=12)

    # Parts knocked away with the front: door, windows, balcony, plants.
    gone = ("b_door_frame", "b_door", "b_handle", "b_uw_glass", "b_uw_mull", "b_uw_head",
            "b_uw_sill", "b_uw_jamb-1", "b_uw_jamb1", "b_bal", "b_bal_front", "b_bal_rail",
            "b_bal_side-1", "b_bal_side1", "b_pot", "b_shrub", "b_gw_glass", "b_gw_head", "b_gw_sill")
    for name in gone:
        k.drop(p[name])
    # A balcony rail lies bent on the ground.
    k.box("bal_rail_bent", (1.9, 0.12, 0.1), at=(1.7, 3.25, 0.17), rot=(0, -7, 22), mat="trim", bevel=0.03)

    # The neighbours keep their frames but lose their glass; shards lie in the recesses.
    for name in ("a_uw_glass", "a_gw_glass", "c_uw_glass", "c_gw_glass"):
        k.drop(p[name])
    for wx, z in ((-3.0, 3.6), (-3.0, 1.3), (5.0, 3.6), (5.0, 1.3)):
        for s in (-1, 1):
            k.box(f"shard_{wx}_{z}_{s}", (0.4, 0.05, 0.3), at=(wx + s * 0.3, 2.62, z + 0.15),
                  rot=(18 * s, 0, 28 * s), mat="glass")

    # Foam: a 3D mass filling the hole, its front reaching 1.6 m out from
    # the wall, a spill on the ground in front, and a growth pushing up
    # through the roof hole. A small lime cluster sits on the crest.
    k.foam_growth("growth", (2.8, 2.2, 3.4), at=(0.0, 3.3, 0.7), mat=foam, seed=3, count=9)
    k.foam_growth("spill", (3.2, 1.6, 0.7), at=(0.0, 3.6, 0.0), mat=foam, seed=6, count=7)
    k.foam_growth("roof_foam", (2.0, 1.6, 1.4), at=(0.55, 1.2, 5.8), mat=foam, seed=9, count=6)
    k.foam_growth("lime", (1.2, 1.0, 1.0), at=(0.3, 3.5, 3.8), mat=foam_lime, seed=11, count=3)

    # The back: the middle house's upper window is broken out, foam in it.
    k.cut(p["b_walls"], k.rock("back_cut", (1.8, 1.0, 1.6), at=(0.0, -2.8, 4.25), seed=13, rough=0.45, detail=2))
    k.drop(p["b_bwu_glass"])
    k.foam_growth("back_foam", (1.1, 0.9, 0.9), at=(0.0, -2.9, 3.75), mat=foam, seed=14, count=4)

    # Rubble at the foot of the hole: chunks of each wall colour, and roof
    # tiles from the middle roof, a few on the step.
    k.rubble("rubble_a", (2.2, 1.2, 0.8), at=(-0.9, 3.2, 0.0), mat="wall_a", seed=4, count=5)
    k.rubble("rubble_b", (2.6, 1.3, 0.9), at=(0.3, 3.3, 0.0), mat="wall_b", seed=5, count=6)
    k.rubble("rubble_c", (2.0, 1.1, 0.7), at=(1.4, 3.2, 0.0), mat="wall_c", seed=6, count=5)
    for i, (x, y, r) in enumerate(((0.9, 3.4, 25), (-0.5, 3.5, -30), (1.8, 3.3, 60), (-1.6, 3.4, 15))):
        k.box(f"tile{i}", (0.6, 0.45, 0.07), at=(x, y, 0.13), rot=(8, -6, r), mat="roof_b", bevel=0.02)
