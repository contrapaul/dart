"""Utility pole, snapped: the top half leans at 40 degrees on its stump,
the crossarm hanging, purple foam and rubble around the base."""

import math
import bpy
from mathutils import Matrix, Vector


def build(k):
    p = k.base("city-utility-pole")
    # Blown away: the cap, all four cable stubs, and the top crossarm.
    for name in [n for n in p if n == "cap" or n.startswith("cab_")
                 or n == "arm_hi" or n.startswith(("ins_arm_hi", "cap_arm_hi"))]:
        k.drop(p.pop(name))
    ZB, TOP = 3.85, 7.5   # break height; the leaning piece ends here
    # Split the pole into a stump and a leaning piece with cuts.
    frag = k.dup(p["pole"], "pole_top")
    k.cut(frag, k.box("cut_lo", (4, 4, 6), at=(0, 0, ZB - 3)))
    k.cut(frag, k.box("cut_hi", (4, 4, 6), at=(0, 0, TOP + 3)))
    k.cut(p["pole"], k.box("cut_top", (4, 4, 6), at=(0, 0, ZB + 3)))
    # Lean the top half 40 degrees about the break point, toward +X.
    stay = {"foot", "band", "pole", "peg0", "peg1", "peg2", "peg3"}
    lean = [ob for n, ob in p.items() if n not in stay] + [frag]
    piv = Vector((0, 0, ZB))
    M = (Matrix.Translation(piv) @ Matrix.Rotation(math.radians(40), 4, "Y")
         @ Matrix.Translation(-piv))
    bpy.context.view_layer.update()
    for ob in lean:
        ob.matrix_world = M @ ob.matrix_world
    # Invasion foam around the foot, with a few lime bubbles.
    foam = k.mat("foam", k.PURPLE, "foam")
    k.foam_growth("foam_base", (1.5, 1.3, 0.85), at=(0, 0, 0), mat=foam, seed=4, count=6)
    for i, at in enumerate(((0.55, 0.35, 0.6), (-0.5, -0.3, 0.75))):
        k.sphere(f"bubble{i}", 0.13, at, mat=k.mat(f"lime{i}", k.LIME, "plastic"),
                 segments=8)
    # Rubble from the snapped tip, heaped at the foot.
    k.rubble("rubble", (1.6, 1.4, 0.5), at=(0.2, 0.1, 0), mat="conc", seed=3)
