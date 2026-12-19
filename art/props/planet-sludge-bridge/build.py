"""Grate bridge: 3 m wide, 5 m long along Y, rails 1 m above the deck."""


def build(k):
    metal = k.mat("metal", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.3)
    light = k.mat("light", k.PL_METAL_L, "metal")
    purple = k.mat("purple", k.PURPLE, "painted", wear=0.2)
    teal = k.mat("teal", k.TEAL, "painted", wear=0.2)
    hazard = k.mat("hazard", k.LIME, "stripes", axis="X")

    deck_z = 0.40
    # Two crossbeams under the deck and two longitudinal girders.
    for y in (-1.6, 1.6):
        k.box(f"cross{y}", (2.8, 0.22, 0.14), at=(0, y, 0.13), mat=dark, bevel=0.03)
    for s in (-1, 1):
        k.box(f"girder{s}", (0.14, 4.8, 0.14), at=(s * 1.32, 0, 0.13), mat=metal, bevel=0.03)
        k.box(f"leg{s}0", (0.18, 0.18, 0.14), at=(s * 1.32, -2.3, 0.07), mat=dark, bevel=0.03)
        k.box(f"leg{s}1", (0.18, 0.18, 0.14), at=(s * 1.32, 2.3, 0.07), mat=dark, bevel=0.03)
    # Deck plate, then grate slats across it.
    k.box("deck", (2.9, 4.9, 0.08), at=(0, 0, deck_z - 0.04), mat=dark, bevel=0.02)
    for i, y in enumerate([ -2.3 + 0.25 * i for i in range(19)]):
        k.box(f"slat{i}", (2.84, 0.09, 0.05), at=(0, y, deck_z + 0.01), mat=metal, bevel=0.01)
    for s in (-1, 1):
        k.box(f"deckbar{s}", (0.07, 4.9, 0.05), at=(s * 0.75, 0, deck_z + 0.01), mat=light, bevel=0.01)
    # Hazard stripes at both ends, across the deck.
    for s in (-1, 1):
        k.box(f"hazard{s}", (2.9, 0.45, 0.03), at=(0, s * 2.22, deck_z + 0.035), mat=hazard, bevel=0.01)
    # Side rails: posts, mid rail, purple top bar.
    for s in (-1, 1):
        x = s * 1.42
        for y in (-2.4, -1.2, 0.0, 1.2, 2.4):
            k.box(f"post{s}_{y}", (0.12, 0.12, 0.93), at=(x, y, deck_z + 0.465), mat=metal, bevel=0.02)
            k.cyl(f"bolt{s}_{y}", 0.035, 0.05, at=(x, y, deck_z + 0.55), mat=light, verts=8)
        k.box(f"mid{s}", (0.09, 4.9, 0.09), at=(x, 0, deck_z + 0.55), mat=teal, bevel=0.02)
        k.box(f"top{s}", (0.14, 5.0, 0.14), at=(x, 0, deck_z + 0.93), mat=purple, bevel=0.03)
    # End face plates and a diagonal brace under each crossbeam.
    for s in (-1, 1):
        k.box(f"endplate{s}", (2.9, 0.06, 0.32), at=(0, s * 2.48, 0.24), mat=purple, bevel=0.02)
        k.box(f"brace{s}", (2.5, 0.1, 0.08), at=(0, s * 0.85, 0.09), rot=(0, 0, 25 * s), mat=dark, bevel=0.01)
