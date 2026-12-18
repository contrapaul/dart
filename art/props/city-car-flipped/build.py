"""Car on its roof: the small city car flipped onto its roof, windows
smashed, and purple foam claiming the upturned underside."""
import math
import bpy
from mathutils import Matrix, Vector


def build(k):
    p = k.base("city-car-small")
    # Smash the windows first, while the panes are still upright and the
    # cutters can stay axis aligned: chew a rotated corner out of each pane.
    smash = [
        ("win_front", (0.45, 0.78, 1.39), (0.36, 0.40, 0.36), 25),
        ("win_front", (-0.50, 0.78, 1.05), (0.30, 0.40, 0.30), -20),
        ("win_back", (-0.48, -0.98, 1.04), (0.36, 0.40, 0.36), -30),
        ("win_back", (0.50, -0.98, 1.38), (0.30, 0.40, 0.30), 15),
        ("win_side10.38", (0.66, 0.56, 1.36), (0.40, 0.36, 0.36), 20),
        ("win_side1-0.45", (0.66, -0.65, 1.08), (0.40, 0.36, 0.36), -25),
        ("win_side-10.38", (-0.66, 0.56, 1.36), (0.40, 0.36, 0.36), 35),
        ("win_side-1-0.45", (-0.66, -0.65, 1.08), (0.40, 0.36, 0.36), -15),
    ]
    for name, at, size, rz in smash:
        k.cut(p[name], k.box("chip", size, at=at, rot=(0, 0, rz)))
    # Flip the whole car onto its roof: 180 degrees about its long axis,
    # then lift so the roof rests on z 0.
    bpy.context.view_layer.update()
    top = max((ob.matrix_world @ Vector(c)).z for ob in p.values() for c in ob.bound_box)
    fix = Matrix.Translation((0, 0, top)) @ Matrix.Rotation(math.pi, 4, "Y")
    for ob in p.values():
        ob.matrix_world = fix @ ob.matrix_world
    # Purple foam claims the upturned underside, between the wheels.
    foam = k.mat("foam", k.PURPLE, "foam")
    k.foam_growth("foam", (1.3, 2.0, 0.45), at=(0, -0.1, 1.24), mat=foam, seed=3)
    lime = k.mat("lime", k.LIME, "foam")
    k.foam_growth("lime", (0.5, 0.5, 0.3), at=(0.3, 0.4, 1.30), mat=lime, seed=5, count=3)
