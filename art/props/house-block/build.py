"""Toy block house: cream cube body with corner posts and a trim band, a teal
tiled pitched roof with a ridge cap and gable vents, an orange door with a
knob and frame, four inset windows (pane + cross muntins + sill), and a
brick chimney on the back slope.

Envelope: x +/-3.0, y +/-3.0, z 0..6.0 (6.0 x 6.0 x 6.0 m).
Body is 5.4 x 5.4 x 4.0; the roof prism (6.0 deep, ridge along Y at z 5.9)
overhangs 0.3 on every side; the ridge cap tops out at z 6.0."""


def build(k):
    wall = k.mat("wall", k.CREAM, "plastic")
    roof = k.mat("roof", k.TEAL, "tiles", colour2=k.TEAL_D)
    trim = k.mat("trim", k.ORANGE, "painted", wear=0.3)
    glass = k.mat("glass", k.SKY, "glow", glow=1.0)
    brick = k.mat("chimney", k.ORANGE_D, "brick")

    # Body: 5.4 x 5.4 x 4.0, bottom on z 0.
    core = k.box("core", (5.4, 5.4, 4.0), at=(0, 0, 2.0), mat=wall, bevel=0.03)

    # Pockets (cutters run past the faces): door + four windows, inset.
    k.cut(core, k.box("cutDoor", (1.5, 0.3, 2.6), at=(0, 2.7, 1.2), mat=wall))
    for sx in (-1, 1):
        k.cut(core, k.box(f"cutWinF{sx}", (1.15, 0.3, 1.15),
                          at=(sx * 1.75, 2.7, 2.5), mat=wall))
        k.cut(core, k.box(f"cutWinS{sx}", (0.3, 1.15, 1.15),
                          at=(sx * 2.7, 0, 2.5), mat=wall))

    # Four corner posts, flush with the body faces.
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(f"post{sx}{sy}", (0.3, 0.3, 4.0), at=(sx * 2.55, sy * 2.55, 2.0),
                  mat=trim, bevel=0.02)

    # Trim band ring under the eaves.
    for s in (-1, 1):
        k.box(f"bandX{s}", (5.56, 0.12, 0.2), at=(0, s * 2.72, 3.9), mat=trim, bevel=0.015)
        k.box(f"bandY{s}", (0.12, 5.56, 0.2), at=(s * 2.72, 0, 3.9), mat=trim, bevel=0.015)

    # Roof: triangular prism, ridge along Y at z 5.9, eaves at z 3.9.
    k.prism("roof", [(-3.01, 3.9), (3.01, 3.9), (0.0, 5.9)], 6.0,
            at=(0, 0, 0), mat=roof, bevel=0.02)

    # Ridge cap, top flush with z 6.0.
    k.box("ridge", (0.28, 6.0, 0.24), at=(0, 0, 5.88), mat=trim, bevel=0.02)

    # Gable vents, flush discs on the front and back roof faces.
    for s in (-1, 1):
        k.cyl(f"vent{s}", 0.22, 0.06, at=(0, s * 2.97, 4.6), rot=(90, 0, 0),
              mat=trim, verts=16)

    # Chimney on the back slope, with a cap.
    k.box("chimney", (0.55, 0.55, 1.3), at=(1.6, -1.4, 4.95), mat=brick, bevel=0.02)
    k.box("chimneyCap", (0.72, 0.72, 0.14), at=(1.6, -1.4, 5.67), mat=trim, bevel=0.015)

    # Door: leaf set into the pocket, knob, and a frame of jambs + lintel.
    k.box("door", (1.3, 0.1, 2.3), at=(0, 2.62, 1.15), mat=trim, bevel=0.015)
    k.sphere("knob", 0.055, at=(0.45, 2.70, 1.15), mat=trim, segments=12)
    for sx in (-1, 1):
        k.box(f"jamb{sx}", (0.12, 0.14, 2.5), at=(sx * 0.81, 2.72, 1.25),
              mat=trim, bevel=0.015)
    k.box("lintel", (1.74, 0.14, 0.14), at=(0, 2.72, 2.57), mat=trim, bevel=0.015)

    # Windows: inset pane, cross muntins, sill. Front pair and side pair.
    for sx in (-1, 1):
        # Front windows on the +Y face.
        k.box(f"paneF{sx}", (0.95, 0.06, 0.95), at=(sx * 1.75, 2.64, 2.5), mat=glass)
        k.box(f"munFv{sx}", (0.06, 0.05, 0.95), at=(sx * 1.75, 2.655, 2.5), mat=trim)
        k.box(f"munFh{sx}", (0.95, 0.05, 0.06), at=(sx * 1.75, 2.655, 2.5), mat=trim)
        k.box(f"sillF{sx}", (1.25, 0.18, 0.09), at=(sx * 1.75, 2.76, 1.88),
              mat=trim, bevel=0.015)
        # Side windows on the +/-X faces.
        k.box(f"paneS{sx}", (0.06, 0.95, 0.95), at=(sx * 2.64, 0, 2.5), mat=glass)
        k.box(f"munSv{sx}", (0.05, 0.95, 0.06), at=(sx * 2.655, 0, 2.5), mat=trim)
        k.box(f"munSh{sx}", (0.05, 0.06, 0.95), at=(sx * 2.655, 0, 2.5), mat=trim)
        k.box(f"sillS{sx}", (0.18, 1.25, 0.09), at=(sx * 2.76, 0, 1.88),
              mat=trim, bevel=0.015)
