"""Door frame: a free-standing chunky frame for a 3 x 3.5 m door. Outside is
4.0 m wide and 4.0 m tall: two 0.5 m posts whose lower 1.2 m is wrapped in a
hazard band standing 0.02 proud on all four sides (the band faces set the
opening at exactly 3.0 m), a 0.5 m panelled concrete header under an orange
cap, steel bolts, and a small glowing lamp on the front (+Y) of the header.
Walls family."""


def build(k):
    post = k.mat("post", k.STEEL, "painted", wear=0.3)
    teal_d = k.mat("teal_d", k.TEAL_D, "painted", wear=0.4)
    hazard = k.mat("hazard", k.ORANGE, "stripes", colour2=k.INK, axis="Z")
    concrete = k.mat("concrete", k.CONCRETE, "panel", colour2=k.CONCRETE_D)
    cap = k.mat("cap", k.ORANGE, "painted")
    bolt = k.mat("bolt", k.STEEL_L, "metal")
    glass = k.mat("glass", k.CORE, "glow", glow=3)

    # Two posts, z 0 to 3.5, centred at x +-1.75. The 0.46 m cores keep the
    # hazard wraps below at exactly 0.5 m, so their inner faces sit at x +-1.5
    # (a 3.0 m clear opening) and their outer faces at x +-2.0 (4.0 m outside).
    for s in (-1, 1):
        x = s * 1.75
        k.box(f"post{s}", (0.46, 0.46, 3.5), at=(x, 0, 1.75), mat=post, bevel=0.02)
        # Hazard stripe wrap: lower 1.2 m of the post, 0.02 proud on all sides.
        k.box(f"hazard{s}", (0.5, 0.5, 1.2), at=(x, 0, 0.6), mat=hazard, bevel=0.02)
        # Bolt heads on the front (+Y) and back (-Y) faces of each post.
        for f in (-1, 1):
            for z in (2.1, 3.1):
                k.cyl(f"bolt{s}{f}{z:.1f}", 0.035, 0.04, at=(x, f * 0.24, z),
                      rot=(90, 0, 0), mat=bolt, verts=12)

    # Header: panelled concrete body z 3.5 to 3.9, orange cap band 3.9 to 4.0.
    k.box("header", (4.0, 0.5, 0.4), at=(0, 0, 3.7), mat=concrete, bevel=0.03)
    k.box("headercap", (4.0, 0.5, 0.1), at=(0, 0, 3.95), mat=cap, bevel=0.02)
    # Bolts along the header, front and back.
    for f in (-1, 1):
        for x in (-1.45, -0.55, 0.55, 1.45):
            k.cyl(f"hbolt{f}{x:+.2f}", 0.035, 0.04, at=(x, f * 0.24, 3.7),
                  rot=(90, 0, 0), mat=bolt, verts=12)

    # Small lamp centred on the front (+Y) of the header: dark plate against
    # the face, a squashed warm glass ball under an orange hood with a finial.
    k.box("lamp_plate", (0.2, 0.03, 0.2), at=(0, 0.265, 3.7), mat=teal_d, bevel=0.01)
    k.sphere("lamp_glass", 0.06, at=(0, 0.28, 3.7), mat=glass,
             scale=(1, 0.5, 1), segments=12)
    k.box("lamp_hood", (0.18, 0.05, 0.05), at=(0, 0.28, 3.785), mat=cap, bevel=0.01)
    k.sphere("lamp_finial", 0.025, at=(0, 0.28, 3.82), mat=teal_d, segments=8)
