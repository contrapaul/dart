"""Toy train engine: boiler, cab, funnel, big wheels, cow catcher at +Y."""


def build(k):
    teal = k.mat("teal_body", k.TEAL, "plastic")
    trim = k.mat("orange_trim", k.ORANGE, "plastic", wear=0.3)
    dark = k.mat("charcoal_dark", k.CHARCOAL, "plastic")
    steel = k.mat("steel", k.STEEL, "metal")
    lamp = k.mat("lamp", k.CREAM, "plastic", glow=2)

    # Chassis frame, from y -2.2 to +2.0, top at z 0.77.
    k.box("chassis", (1.34, 4.2, 0.3), at=(0, -0.1, 0.62), mat=dark, bevel=0.02)

    # Wheels: three axles, big middle drivers, tyres outboard of the chassis.
    for y, r in ((1.2, 0.38), (-0.15, 0.5), (-1.55, 0.42)):
        k.cyl(f"axle{y}", 0.06, 1.56, at=(0, y, r), rot=(0, 90, 0), mat=steel, verts=12)
        for s in (-1, 1):
            k.cyl(f"tyre{y}{s}", r, 0.16, at=(s * 0.78, y, r), rot=(0, 90, 0), mat=dark, verts=16, bevel=0.01)
            k.cyl(f"hub{y}{s}", 0.18, 0.2, at=(s * 0.78, y, r), rot=(0, 90, 0), mat=trim, verts=12, bevel=0.01)

    # Boiler along Y, front at y +1.75, plus bands and the smokebox front cap.
    k.cyl("boiler", 0.55, 2.25, at=(0, 0.625, 1.32), rot=(90, 0, 0), mat=teal, verts=24, bevel=0.02)
    for y in (0.05, 1.05):
        k.torus(f"band{y}", 0.565, 0.025, at=(0, y, 1.32), rot=(90, 0, 0), mat=trim)
    k.cyl("smokebox", 0.585, 0.09, at=(0, 1.77, 1.32), rot=(90, 0, 0), mat=trim, verts=24, bevel=0.01)
    k.cyl("headlight", 0.14, 0.12, at=(0, 1.84, 1.32), rot=(90, 0, 0), mat=lamp, verts=16)

    # Firebox block joining the boiler to the cab.
    k.box("firebox", (1.2, 0.55, 1.1), at=(0, -0.72, 1.32), mat=teal, bevel=0.02)

    # Funnel and steam dome on top of the boiler, whistle beside the dome.
    k.lathe("funnel", [(0, 0), (0.26, 0), (0.17, 0.3), (0.3, 0.44), (0.3, 0.52), (0, 0.52)],
            at=(0, 1.15, 1.86), mat=trim, verts=24)
    k.sphere("dome", 0.3, at=(0, 0.3, 1.82), mat=trim, scale=(1, 1, 0.8))
    k.cyl("whistle", 0.05, 0.18, at=(0.18, 0.16, 1.91), mat=steel, verts=12)

    # Handrails down both sides of the boiler.
    for s in (-1, 1):
        k.cyl(f"rail{s}", 0.035, 2.1, at=(s * 0.545, 0.62, 1.45), rot=(90, 0, 0), mat=steel, verts=12)

    # Cab at the back: body, skirt band, dark windows, overhanging roof.
    k.box("cab", (1.4, 1.2, 1.35), at=(0, -1.4, 1.445), mat=teal, bevel=0.03)
    k.box("cab_skirt", (1.4, 1.24, 0.08), at=(0, -1.4, 0.81), mat=trim, bevel=0.02)
    for s in (-1, 1):
        k.box(f"window{s}", (0.06, 0.6, 0.5), at=(s * 0.71, -1.45, 1.65), mat=dark)
    k.box("window_back", (0.6, 0.06, 0.45), at=(0, -2.01, 1.65), mat=dark)
    k.box("roof", (1.72, 1.44, 0.12), at=(0, -1.4, 2.18), mat=trim, bevel=0.03)

    # Cow catcher at the front: a wedge sloping down toward +Y with slat bars.
    k.wedge("cowcatcher", (1.66, 0.62, 0.55), at=(0, 2.0, 0.275), rot=(0, 0, 180), mat=trim)
    for x in (-0.62, -0.21, 0.21, 0.62):
        k.box(f"slat{x}", (0.07, 0.72, 0.06), at=(x, 2.02, 0.29), rot=(-41.6, 0, 0), mat=dark)

    # Front buffer beam with two buffers, and a rear beam with a coupling hook.
    k.box("buffer_beam", (1.6, 0.14, 0.26), at=(0, 1.97, 0.6), mat=dark, bevel=0.02)
    for s in (-1, 1):
        k.cyl(f"buffer{s}", 0.09, 0.24, at=(s * 0.55, 2.1, 0.6), rot=(90, 0, 0), mat=steel, verts=12, bevel=0.01)
    k.box("rear_beam", (1.1, 0.12, 0.2), at=(0, -2.24, 0.6), mat=dark, bevel=0.02)
    k.cyl("hook", 0.06, 0.16, at=(0, -2.34, 0.52), rot=(90, 0, 0), mat=steel, verts=12)