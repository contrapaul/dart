"""Railing: 4.0 x 0.1 x 1.1 m safety railing. Three steel posts on dark
foot plates, a round orange top rail and a round orange middle rail with
teal ball end caps, teal bands on the posts (wall-4m family look)."""


def build(k):
    rail = k.mat("rail", k.ORANGE, "painted", wear=0.4)
    post = k.mat("post", k.STEEL, "painted", wear=0.3)
    foot = k.mat("foot", k.STEEL_D, "painted", wear=0.4)
    accent = k.mat("accent", k.TEAL, "painted")

    TOP_Z = 1.05   # top rail centre; r 0.05 puts the top at 1.1
    MID_Z = 0.55

    # Round rails, full 4.0 m length along X.
    k.cyl("toprail", 0.05, 4.0, at=(0, 0, TOP_Z), rot=(0, 90, 0), mat=rail, verts=12, bevel=0.005)
    k.cyl("midrail", 0.035, 4.0, at=(0, 0, MID_Z), rot=(0, 90, 0), mat=rail, verts=8, bevel=0.005)
    # Ball end caps, staying inside the 4.0 x 0.1 envelope.
    for s in (-1, 1):
        k.sphere(f"topcap{s}", 0.05, at=(s * 1.95, 0, TOP_Z), mat=accent, segments=6)
        k.sphere(f"midcap{s}", 0.035, at=(s * 1.965, 0, MID_Z), mat=accent, segments=6)

    # Three posts from the feet up into the top rail.
    for x in (-1.9, 0.0, 1.9):
        k.box(f"foot{x:+.1f}", (0.2, 0.1, 0.05), at=(x, 0, 0.025), mat=foot, bevel=0.01)
        k.box(f"post{x:+.1f}", (0.08, 0.08, 1.0), at=(x, 0, 0.55), mat=post, bevel=0.015)
        # Teal band around the post above the middle rail.
        k.box(f"band{x:+.1f}", (0.095, 0.095, 0.06), at=(x, 0, 0.85), mat=accent, bevel=0.01)
