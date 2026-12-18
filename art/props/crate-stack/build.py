"""Crate stack: two toy crates side by side and one turned a little on top,
in three colours. Crate-small family look: recessed panels, thick frame on
every edge, a diagonal brace on the front (+Y)."""
import math


def _crate(k, tag, panel, frame, sx, sy, sz, at, rz=0.0):
    """One toy crate of size (sx, sy, sz) standing on at[2], spun rz degrees
    about Z. Built in its own frame, then placed in the world."""
    F = 0.09                                   # frame thickness
    c, s = math.cos(math.radians(rz)), math.sin(math.radians(rz))

    def put(name, size, lx, ly, lz, mat, bevel, tilt=0.0):
        k.box(f"{tag}_{name}", size,
              at=(at[0] + lx * c - ly * s, at[1] + lx * s + ly * c, at[2] + lz),
              rot=(0, tilt, rz), mat=mat, bevel=bevel)

    # The inner block, a little smaller so the panels sit recessed.
    put("core", (sx - 0.04, sy - 0.04, sz - 0.04), 0, 0, sz / 2, panel, 0.01)
    # Twelve frame bars, one along each edge.
    hx, hy = sx / 2 - F / 2, sy / 2 - F / 2
    for ix in (-1, 1):
        for iy in (-1, 1):
            put(f"post{ix}{iy}", (F, F, sz), ix * hx, iy * hy, sz / 2, frame, 0.02)
    for iz in (F / 2, sz - F / 2):
        for sg in (-1, 1):
            put(f"rx{sg}{iz:.2f}", (sx, F, F), 0, sg * hy, iz, frame, 0.02)
            put(f"ry{sg}{iz:.2f}", (F, sy, F), sg * hx, 0, iz, frame, 0.02)
    # A diagonal brace on the front panel, in the recess between the frame bars.
    L = min(sx, sz) * 1.05
    put("brace", (L, 0.05, 0.08), 0, sy / 2 - 0.035, sz / 2, frame, 0.01, tilt=45)


def build(k):
    orange_p = k.mat("crate_orange", k.ORANGE, "plastic")
    orange_f = k.mat("crate_orange_frame", k.ORANGE_D, "plastic", wear=0.5)
    purple_p = k.mat("crate_purple", k.PURPLE, "plastic")
    purple_f = k.mat("crate_purple_frame", k.PURPLE_D, "plastic", wear=0.5)
    teal_p = k.mat("crate_teal", k.TEAL, "plastic")
    teal_f = k.mat("crate_teal_frame", k.TEAL_D, "plastic", wear=0.5)
    # Two side by side on the ground, one turned and sitting on top of both.
    _crate(k, "a", orange_p, orange_f, 1.00, 1.12, 0.80, (-0.50, 0, 0))
    _crate(k, "b", purple_p, purple_f, 1.00, 1.12, 0.80, (0.50, 0, 0))
    _crate(k, "c", teal_p, teal_f, 0.92, 0.95, 0.80, (0.08, 0, 0.79), rz=15)
