"""Small platform: a 2 x 2 m deck 1 m tall on a steel frame: four legs on
concrete pads, perimeter and mid rails, two cross braces, a metal deck plate
and a hazard-striped edge ring (orange and ink)."""


def build(k):
    steel = k.mat("steel", k.STEEL, "metal", axis="Z")
    deck = k.mat("deck", k.STEEL_L, "panel", colour2=k.STEEL_D)
    hazard = k.mat("hazard", k.ORANGE, "stripes", colour2=k.INK, axis="Y")
    pad = k.mat("pad", k.CONCRETE, "concrete")

    LEG = 0.16           # leg section, square
    OFF = 0.87           # leg centre offset from the middle
    ZC = 0.95            # deck and ring centre height (they span 0.90 to 1.00)

    # Four legs on concrete pads, leg tops flush with the deck underside.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"pad{sx}{sy}", (0.26, 0.26, 0.07), at=(sx * OFF, sy * OFF, 0.035),
                  mat=pad, bevel=0.02)
            k.box(f"leg{sx}{sy}", (LEG, LEG, 0.83), at=(sx * OFF, sy * OFF, 0.485),
                  mat=steel, bevel=0.02)

    # Frame: perimeter rails under the deck, mid rails between the legs.
    for s in (-1, 1):
        k.box(f"railx{s}", (1.74, 0.12, 0.12), at=(0, s * OFF, 0.84), mat=steel, bevel=0.015)
        k.box(f"raily{s}", (0.12, 1.74, 0.12), at=(s * OFF, 0, 0.84), mat=steel, bevel=0.015)
        k.box(f"midx{s}", (1.74, 0.10, 0.10), at=(0, s * OFF, 0.44), mat=steel, bevel=0.012)
        k.box(f"midy{s}", (0.10, 1.74, 0.10), at=(s * OFF, 0, 0.44), mat=steel, bevel=0.012)
    # Two cross braces carrying the deck between the side rails.
    for s in (-1, 1):
        k.box(f"brace{s}", (1.66, 0.10, 0.12), at=(0, s * 0.44, 0.84), mat=steel, bevel=0.012)

    # Hazard ring: four boxes forming the striped edge, outer faces exactly
    # on the 2 x 2 footprint, flush with the deck top. Front and back bands
    # take the full width so the corners stay striped.
    k.box("ringF", (2.0, 0.18, 0.10), at=(0, 0.91, ZC), mat=hazard, bevel=0.01)
    k.box("ringB", (2.0, 0.18, 0.10), at=(0, -0.91, ZC), mat=hazard, bevel=0.01)
    k.box("ringL", (0.18, 1.64, 0.10), at=(-0.91, 0, ZC), mat=hazard, bevel=0.01)
    k.box("ringR", (0.18, 1.64, 0.10), at=(0.91, 0, ZC), mat=hazard, bevel=0.01)

    # Metal deck plate filling the middle of the ring; the panel seams cross
    # at the middle, so the top reads as four plates.
    k.box("deckplate", (1.66, 1.66, 0.10), at=(0, 0, ZC), mat=deck, bevel=0.012)

    # Rivets near the corners of the deck plate, flush with the top.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(f"rivet{sx}{sy}", 0.03, 0.02, at=(sx * 0.72, sy * 0.72, 0.99),
                  mat=steel, verts=12, bevel=0.004)