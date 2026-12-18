"""Giant toy ball: one sphere coloured in eight lune segments
(purple, orange, lime, cream), cream caps where the seams meet at the
poles, and a small valve near the top. The bottom is squashed a touch
so the ball sits."""


def build(k):
    purple = k.mat("lune_purple", k.PURPLE, "plastic")
    orange = k.mat("lune_orange", k.ORANGE, "plastic")
    lime = k.mat("lune_lime", k.LIME, "plastic")
    cream = k.mat("trim_cream", k.CREAM, "plastic")
    # The ball: eight lune segments round Z, turned 22 degrees so a seam
    # is not straight on, squashed slightly in Z so it sits.
    k.sphere("ball", 0.75, at=(0, 0, 0.75), rot=(0, 0, 22),
             scale=(1, 1, 0.97), segments=16,
             lunes=[purple, orange, lime, cream, purple, orange, lime, cream])
    # Cream caps where the seams meet at the poles. Both are half hidden
    # inside the ball (the 0.97 squash puts the top seam at z 1.4775, so the
    # top cap centres at 1.485 to stay seated); the bottom one touches z 0
    # and the top one reaches z 1.50.
    k.cyl("cap_top", 0.12, 0.03, at=(0, 0, 1.485), mat=cream, verts=16)
    k.cyl("cap_bot", 0.12, 0.03, at=(0, 0, 0.015), mat=cream, verts=16)
    # A small valve on the front (+Y), near the top, axis along the
    # surface normal there (30 degrees off vertical, pointing +Y).
    k.cyl("valve", 0.03, 0.06, at=(0, 0.375, 1.38), rot=(-30, 0, 0),
          mat=cream, verts=12)
