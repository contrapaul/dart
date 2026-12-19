"""Factory hall: gunmetal panel walls on a plum rock foot, curved roof,
front roller-door opening, glowing mint windows high up, roof pipes and vents."""


def build(k):
    W, D, H = 16.0, 12.0, 9.0
    T = 0.6
    panel = k.mat("panel", k.PL_METAL, "panel", colour2=k.PL_METAL_D, wear=0.3)
    rock = k.mat("rock", k.PL_ROCK, "rock", colour2=k.PL_ROCK_D)
    band = k.mat("band", k.PURPLE_D, "painted", wear=0.3)
    cap = k.mat("cap", k.PURPLE, "painted", wear=0.2)
    stripe = k.mat("stripe", k.LIME, "stripes", axis="Y")
    metal = k.mat("metal", k.PL_METAL_L, "metal")
    dark = k.mat("dark", k.PL_METAL_D, "painted", wear=0.2)
    glow = k.mat("glow", k.SLUDGE_MINT, "glow", glow=2.0)
    lamp = k.mat("lamp", k.SLUDGE, "glow", glow=2.5)

    # Rock foot and stripe band, split at the front opening (x -2..2).
    k.box("foot_back", (W, D - 0.6, 0.6), at=(0, -0.3, 0.3), mat=rock, bevel=0.06)
    for s in (-1, 1):
        k.box(f"foot_front{s}", (6.0, 0.6, 0.6), at=(s * 5.0, D / 2 - 0.3, 0.3), mat=rock, bevel=0.06)
        k.box(f"stripe_front{s}", (6.0, 0.52, 0.3), at=(s * 5.0, D / 2 - 0.3, 0.75), mat=stripe, bevel=0.02)
    k.box("stripe_back", (W, D - 0.6, 0.3), at=(0, -0.3, 0.75), mat=stripe, bevel=0.02)
    # Panel walls: back, sides, front split around the opening.
    k.box("wall_back", (W, T, 5.9), at=(0, -D / 2 + T / 2, 0.9 + 2.95), mat=panel, bevel=0.03)
    for s in (-1, 1):
        k.box(f"wall_side{s}", (T, D - 2 * T, 5.9), at=(s * (W / 2 - T / 2), 0, 0.9 + 2.95), mat=panel, bevel=0.03)
        k.box(f"wall_front{s}", (6.0, T, 5.9), at=(s * 5.0, D / 2 - T / 2, 0.9 + 2.95), mat=panel, bevel=0.03)
    k.box("wall_front_top", (4.0, T, 2.3), at=(0, D / 2 - T / 2, 5.65), mat=panel, bevel=0.03)
    # Dark interior behind the opening, set back 0.4 m.
    k.box("interior", (3.9, 0.3, 4.4), at=(0, D / 2 - 0.45, 2.2), mat=dark)
    # Curved roof, arc profile across X, extruded along Y.
    prof = [(-8.0, 0.0), (-7.0, 0.55), (-4.0, 1.35), (-2.0, 1.85), (0.0, 2.0),
            (2.0, 1.85), (4.0, 1.35), (7.0, 0.55), (8.0, 0.0)]
    k.prism("roof", prof, D, at=(0, 0, 6.8), mat=panel, bevel=0.04)
    # Roof ridge cap and eave bands.
    k.box("ridge", (0.5, D, 0.35), at=(0, 0, 8.82), mat=cap, bevel=0.08)
    for s in (-1, 1):
        k.box(f"eave{s}", (0.3, D, 0.3), at=(s * 7.85, 0, 6.95), mat=band, bevel=0.04)
    # Purple bands and ribs on the walls, above the opening.
    for z in (3.2, 6.2):
        k.box(f"band_back{z}", (W, T + 0.02, 0.25), at=(0, -D / 2 + T / 2, z), mat=band, bevel=0.03)
        for s in (-1, 1):
            k.box(f"band_side{s}_{z}", (T + 0.02, D - 2 * T, 0.25), at=(s * (W / 2 - T / 2), 0, z), mat=band, bevel=0.03)
            k.box(f"band_front{s}_{z}", (6.0, T + 0.02, 0.25), at=(s * 5.0, D / 2 - T / 2, z), mat=band, bevel=0.03)
    for x in (-7.8, -4.6, -2.4, 2.4, 4.6, 7.8):
        for s in (-1, 1):
            k.box(f"rib_front{x:+.1f}_{s}", (0.22, T + 0.02, 5.9), at=(x, s * (D / 2 - T / 2), 3.85), mat=band, bevel=0.03)
    # Half-raised roller door: lower half closed, upper half open.
    k.cyl("door_housing", 0.35, 4.4, at=(0, D / 2 - 0.35, 4.75), rot=(0, 90, 0), mat=metal, verts=16, bevel=0.03)
    k.box("door", (3.9, 0.1, 2.2), at=(0, D / 2 - 0.03, 1.15), mat=dark, bevel=0.03)
    for i in range(4):
        k.box(f"door_rib{i}", (3.9, 0.06, 0.09), at=(0, D / 2, 0.45 + i * 0.5), mat=metal, bevel=0.02)
    # Lime hazard stripes around the opening.
    for s in (-1, 1):
        k.box(f"hazard_side{s}", (0.3, 0.08, 4.5), at=(s * 2.15, D / 2 - 0.02, 2.25), mat=stripe, bevel=0.02)
    k.box("hazard_top", (4.6, 0.08, 0.3), at=(0, D / 2 - 0.02, 4.65), mat=stripe, bevel=0.02)
    # Rows of glowing mint windows high up, with cream-free metal frames.
    for x in (-6.5, -4.5, -2.5, 2.5, 4.5, 6.5):
        for s in (-1, 1):
            k.box(f"win_front{x:+.1f}_{s}", (1.3, 0.12, 1.1), at=(x, s * (D / 2 + 0.02), 5.85), mat=glow, bevel=0.03)
            k.box(f"win_frame_front{x:+.1f}_{s}", (1.5, 0.08, 1.3), at=(x, s * (D / 2 - 0.02), 5.85), mat=metal, bevel=0.02)
    for y in (-4.0, -1.3, 1.3, 4.0):
        for s in (-1, 1):
            k.box(f"win_side{s}_{y:+.1f}", (0.12, 1.3, 1.1), at=(s * (W / 2 - 0.02), y, 5.85), mat=glow, bevel=0.03)
            k.box(f"win_frame_side{s}_{y:+.1f}", (0.08, 1.5, 1.3), at=(s * (W / 2 - 0.02), y, 5.85), mat=metal, bevel=0.02)
    # Rivets along the front bands, in rows of five.
    for z in (3.2, 6.2):
        for x in (-7.0, -3.5, 0.0, 3.5, 7.0):
            k.cyl(f"rivet{z}_{x:+.1f}", 0.05, 0.06, at=(x, D / 2 - 0.02, z), rot=(90, 0, 0), mat=metal, verts=8)
    # Sludge lamps in rows of three: on the back at 2.2 m, and on the front
    # above the door (Claude's review: the middle one sat on the door).
    rows = [(x, -1, 2.2) for x in (-5.0, 0.0, 5.0)] + [(x, 1, 5.3) for x in (-1.2, 0.0, 1.2)]
    for x, s, z in rows:
        k.cyl(f"lamp_ring{x:+.1f}_{s}", 0.26, 0.1, at=(x, s * (D / 2 - 0.02), z), rot=(90, 0, 0), mat=metal, verts=16, bevel=0.02)
        k.sphere(f"lamp{x:+.1f}_{s}", 0.19, at=(x, s * (D / 2 - 0.02), z), mat=lamp, segments=12, scale=(1, 0.45, 1))
    # Roof pipes, vents and a vent stack.
    k.pipe("roof_pipe", [(-6.0, -3.0, 8.0), (-6.0, 3.0, 8.0), (-3.0, 3.0, 8.0), (-3.0, 3.0, 7.4)], 0.22, mat=metal)
    k.pipe("roof_pipe2", [(4.0, -3.5, 8.2), (4.0, 3.0, 8.2), (6.5, 3.0, 8.2)], 0.22, mat=metal)
    for x, y, z in ((-4.5, -1.0, 8.1), (1.5, -2.0, 8.5), (5.5, 1.5, 7.8)):
        k.cyl(f"vent{x:+.1f}_{y:+.1f}", 0.5, 0.7, at=(x, y, z), mat=band, verts=16, bevel=0.04)
        k.cyl(f"vent_cap{x:+.1f}_{y:+.1f}", 0.62, 0.18, at=(x, y, z + 0.4), mat=metal, verts=16, bevel=0.03)
