"""The props kit: shared helpers for every model under art/props/.

A model is art/props/<id>/build.py with one function, build(k), that makes
parts with the helpers below (k is this module). kit.run(id) clears the
scene, calls build, then joins the parts, unwraps them, bakes the procedural
materials to textures, exports public/models/props/<id>.glb and renders
art/props/<id>/preview.png (two views and a 1.75 m person for scale) and a
thumbnail for the map builder.

Axes: metres, Z up, the model's FRONT faces +Y (the game's -z after export).
The origin is put at the bottom centre of the bounding box by finish().

Run from the Blender MCP:
    import sys; sys.path.insert(0, "/Users/paul/Documents/GitHub/dart/art/props")
    import importlib, kit; importlib.reload(kit); print(kit.run("crate-small"))
Run headless:
    Blender -b --python art/props/kit.py -- crate-small [more ids]
"""
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "public" / "models" / "props"
THUMBS = OUT / "thumbs"
CATALOG = HERE / "catalog.json"

# --------------------------------------------------------------------------
# Palette (design/CONTENT-PLAN.md 3.4 and the toy-plastic world, PLAN 8.1).
# Foamer colours are fine on the world too; pink, dart blue and dart yellow
# are kept for gameplay meanings, so props use them only as small accents.
PURPLE_L, PURPLE, PURPLE_D = "#c9a4ff", "#9b5cff", "#5b2fb8"
ORANGE_L, ORANGE, ORANGE_D = "#ffb070", "#ff7a1a", "#c24e00"
LIME_L, LIME, LIME_D = "#d4ff7a", "#b6ff3b", "#6fae12"
INK, CREAM, CORE = "#2a2340", "#fff6e8", "#ffe9a8"
TEAL, TEAL_D = "#2bb8a6", "#17776c"
RED, RED_D = "#e8414f", "#a8222e"
NAVY = "#2c3e66"
SKY = "#7fc8f8"
STEEL, STEEL_D, STEEL_L = "#8a96a3", "#59626d", "#b6c3cf"
CONCRETE, CONCRETE_D, CONCRETE_L = "#a7a39b", "#7b776f", "#c9c5bc"
CHARCOAL = "#2b2b33"
WOOD, WOOD_D = "#c8945a", "#8f6236"
GRASS, GRASS_D = "#7cc04a", "#4f8a2c"
DIRT, DIRT_D = "#9a6e48", "#6b4a30"
SAND = "#e2c98f"
ROCK, ROCK_D, ROCK_L = "#8c8580", "#5d5753", "#b3aca5"
WHITE = "#f4f1ea"
# The city (CITY-01): 1990s colourful town. Pastel walls, strong roofs.
WALL_MINT, WALL_SKY, WALL_PEACH, WALL_LILAC, WALL_CREAM = "#bfe8d2", "#bcdcf2", "#ffd2b3", "#dccbf2", "#f6ead2"
ROOF_RED, ROOF_BLUE, ROOF_GREEN, ROOF_TERRA = "#d6474d", "#3e6fc2", "#3f9b6c", "#c4683f"
ASPHALT, ASPHALT_L = "#4a4a52", "#6b6b73"
GLASS = "#5b8fb8"
# The Foamer planet (PLANET-01): an industrial world that makes Foamers.
# Darker than the toy box, never red or orange like lava: plum rock, gunmetal
# with a violet cast, and glowing lime and mint foam sludge.
PL_ROCK, PL_ROCK_D, PL_ROCK_L = "#4d4360", "#30293f", "#75688c"
PL_METAL, PL_METAL_D, PL_METAL_L = "#555b70", "#363b4b", "#7d859b"
SLUDGE, SLUDGE_MINT = "#a6ff4d", "#3de8c0"

SIZE_CLASSES = {
    # tris budget, base colour texture size (normal and ORM are half), GLB cap in bytes
    "small": (2000, 512, 350_000),
    "medium": (6000, 1024, 700_000),
    "large": (14000, 1024, 1_000_000),
    "xl": (20000, 2048, 2_000_000),  # whole city buildings (CITY-01)
}

DEG = math.pi / 180
METAL_CAP = 0.6

_parts = []
_mats = {}


def hex_rgb(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


# --------------------------------------------------------------------------
# Scene


def reset():
    """Empty the scene without reloading the file (the MCP server lives in it)."""
    global _parts, _mats
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.cameras, bpy.data.lights, bpy.data.curves):
        for item in list(coll):
            if item.users == 0 or coll in (bpy.data.meshes, bpy.data.materials):
                coll.remove(item)
    _parts, _mats = [], {}


def _link(name, bm, mat, at, rot, smooth_angle=35):
    me = bpy.data.meshes.new(name)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if e.is_manifold and len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0) < smooth_angle * DEG
        else:
            e.smooth = False
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = at
    ob.rotation_euler = tuple(r * DEG for r in rot)
    if mat is not None:
        me.materials.append(mat if isinstance(mat, bpy.types.Material) else _mats[mat])
    _parts.append(ob)
    return ob


def _bevel(bm, width, segments):
    if width > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=width, segments=segments,
                        affect="EDGES", profile=0.5, clamp_overlap=True)


# --------------------------------------------------------------------------
# Parts. Every helper takes at (centre, metres), rot (degrees XYZ) and mat
# (a material from mat()). They return the Blender object.


def box(name, size, at=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=0.0, segments=2):
    """A box of full size (x, y, z) centred on at. bevel rounds every edge."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    _bevel(bm, min(bevel, min(size) * 0.45), segments)
    return _link(name, bm, mat, at, rot)


def cyl(name, r, h, at=(0, 0, 0), rot=(0, 0, 0), mat=None, r2=None, verts=24, bevel=0.0, segments=2):
    """A cylinder along Z (radius r, height h) centred on at. r2 gives a cone or frustum top radius."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts, radius1=r,
                          radius2=r if r2 is None else r2, depth=h)
    if bevel > 0:
        caps = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 50 * DEG]
        bmesh.ops.bevel(bm, geom=caps, offset=min(bevel, h * 0.45), segments=segments, affect="EDGES", clamp_overlap=True)
    return _link(name, bm, mat, at, rot)


def sphere(name, r, at=(0, 0, 0), rot=(0, 0, 0), mat=None, scale=(1, 1, 1), segments=16, lunes=None):
    """A ball. lunes=[mat, mat, ...] colours it in equal segments round Z, like a beach ball
    (segments*2 should divide evenly by the number of lunes)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments * 2, v_segments=segments, radius=r)
    bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    if lunes:
        n = len(lunes)
        for f in bm.faces:
            c = f.calc_center_median()
            a = (math.atan2(c.y, c.x) + 2 * math.pi) % (2 * math.pi)
            f.material_index = min(n - 1, int(a / (2 * math.pi) * n))
        ob = _link(name, bm, lunes[0], at, rot, smooth_angle=80)
        for m in lunes[1:]:
            ob.data.materials.append(m)
        return ob
    return _link(name, bm, mat, at, rot, smooth_angle=80)


def torus(name, R, r, at=(0, 0, 0), rot=(0, 0, 0), mat=None, major=24, minor=10):
    """A ring in the XY plane: R to the tube's centre, r the tube radius."""
    bm = bmesh.new()
    rings = []
    for i in range(major):
        a = 2 * math.pi * i / major
        ring = []
        for j in range(minor):
            b = 2 * math.pi * j / minor
            d = R + r * math.cos(b)
            ring.append(bm.verts.new((d * math.cos(a), d * math.sin(a), r * math.sin(b))))
        rings.append(ring)
    for i in range(major):
        for j in range(minor):
            a, b = rings[i], rings[(i + 1) % major]
            bm.faces.new((a[j], b[j], b[(j + 1) % minor], a[(j + 1) % minor]))
    return _link(name, bm, mat, at, rot, smooth_angle=80)


def lathe(name, profile, at=(0, 0, 0), rot=(0, 0, 0), mat=None, verts=24):
    """Spin a profile of (radius, z) points round Z. Start and end at radius 0 to close it."""
    bm = bmesh.new()
    rings = []
    for (r, z) in profile:
        if r <= 1e-6:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / verts), r * math.sin(2 * math.pi * i / verts), z)) for i in range(verts)])
    for a, b in zip(rings, rings[1:]):
        for i in range(verts):
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[(i + 1) % verts], b[i]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[(i + 1) % verts], b[0]))
            else:
                bm.faces.new((a[i], a[(i + 1) % verts], b[(i + 1) % verts], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _link(name, bm, mat, at, rot)


def prism(name, points, depth, at=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=0.0):
    """Extrude a closed 2D outline [(x, z), ...] (counter-clockwise, seen from +Y) along Y by depth, centred."""
    bm = bmesh.new()
    front = [bm.verts.new((x, -depth / 2, z)) for x, z in points]
    back = [bm.verts.new((x, depth / 2, z)) for x, z in points]
    n = len(points)
    bm.faces.new(front[::-1])
    bm.faces.new(back)
    for i in range(n):
        bm.faces.new((front[i], front[(i + 1) % n], back[(i + 1) % n], back[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _bevel(bm, bevel, 2)
    return _link(name, bm, mat, at, rot)


def wedge(name, size, at=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=0.0):
    """A ramp: full size (x, y, z); the slope rises from the -Y edge to full height at +Y."""
    x, y, z = (s / 2 for s in size)
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, y, z), (x, y, z)]]
    for f in [(0, 3, 2, 1), (0, 1, 5, 4), (0, 4, 3), (1, 2, 5), (3, 4, 5, 2)]:
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _bevel(bm, bevel, 2)
    return _link(name, bm, mat, at, rot)


def tube(name, r_out, r_in, h, at=(0, 0, 0), rot=(0, 0, 0), mat=None, verts=24):
    """A hollow pipe along Z."""
    return lathe(name, [(r_in, -h / 2), (r_out, -h / 2), (r_out, h / 2), (r_in, h / 2), (r_in, -h / 2)], at, rot, mat, verts)


def pipe(name, path, r, mat=None, verts=12, joints=True):
    """A pipe through a list of points, one cylinder per run and a ball at each bend."""
    obs = []
    for i, (a, b) in enumerate(zip(path, path[1:])):
        a, b = Vector(a), Vector(b)
        d = b - a
        ob = cyl(f"{name}.{i}", r, d.length, at=tuple((a + b) / 2), mat=mat, verts=verts)
        ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        obs.append(ob)
    if joints:
        for i, p in enumerate(path[1:-1]):
            obs.append(sphere(f"{name}.j{i}", r * 1.02, at=p, mat=mat, segments=8))
    return obs


def rock(name, size, at=(0, 0, 0), rot=(0, 0, 0), mat=None, seed=1, rough=0.35, detail=3, flat_bottom=True):
    """A lumpy rock of about full size (x, y, z): an icosphere pushed by seeded noise."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=0.5)
    off = Vector((seed * 7.31, seed * 3.17, seed * 5.53))
    for v in bm.verts:
        n = noise.noise(v.co * 2.2 + off) * rough + noise.noise(v.co * 5.0 + off) * rough * 0.35
        v.co = v.co * (1 + n)
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    if flat_bottom:
        low = min(v.co.z for v in bm.verts) + size[2] * 0.12
        for v in bm.verts:
            v.co.z = max(v.co.z, low)
    return _link(name, bm, mat, at, rot, smooth_angle=50)


def dup(ob, name, at=None, rot=None, scale=None):
    """A copy of a part (its own mesh) at a new place."""
    new = ob.copy()
    new.data = ob.data.copy()
    new.name = name
    bpy.context.scene.collection.objects.link(new)
    if at is not None:
        new.location = at
    if rot is not None:
        new.rotation_euler = tuple(r * DEG for r in rot)
    if scale is not None:
        new.scale = scale
    _parts.append(new)
    return new


def cut(target, cutter, op="DIFFERENCE"):
    """Boolean: cut (or union, intersect) the cutter out of target, then delete the cutter."""
    bpy.context.view_layer.update()
    if not cutter.data.materials and target.data.materials:
        # The cut faces take the target's material, not an empty slot.
        cutter.data.materials.append(target.data.materials[0])
    mod = target.modifiers.new("cut", "BOOLEAN")
    mod.operation = op
    mod.object = cutter
    mod.solver = "EXACT"
    _apply(target)
    if cutter in _parts:
        _parts.remove(cutter)
    bpy.data.objects.remove(cutter, do_unlink=True)
    return target


def base(asset_id):
    """Build another model's parts into this one: a damaged version starts from its
    approved pristine model. Returns {part name: part}. Parts are named as in that build.py."""
    path = HERE / asset_id / "build.py"
    ns = {"__file__": str(path), "__name__": f"props_base_{asset_id.replace('-', '_')}"}
    exec(compile(path.read_text(), str(path), "exec"), ns)
    start = len(_parts)
    ns["build"](sys.modules[__name__])
    return {o.name: o for o in _parts[start:]}


def drop(ob):
    """Delete a part (a piece the damage knocked away)."""
    if ob in _parts:
        _parts.remove(ob)
    bpy.data.objects.remove(ob, do_unlink=True)


def foam_growth(name, size, at=(0, 0, 0), mat=None, seed=1, count=9):
    """Invading foam: a cluster of seeded bubbles filling about size (x, y, z), resting on at's z.
    Returns the bubbles (separate parts; they join with the rest at finish)."""
    import random
    rnd = random.Random(seed)
    sx, sy, sz = size
    out = []
    for i in range(count):
        r = min(sx, sy, sz) * rnd.uniform(0.22, 0.45)
        x = at[0] + rnd.uniform(-0.5, 0.5) * max(sx - 2 * r, 0)
        y = at[1] + rnd.uniform(-0.5, 0.5) * max(sy - 2 * r, 0)
        z = at[2] + r * 0.7 + rnd.uniform(0, 1) * max(sz - 2 * r, 0)
        out.append(sphere(f"{name}_{i}", r, (x, y, z), mat=mat, segments=8,
                          scale=(1, 1, rnd.uniform(0.75, 1.0))))
    return out


def rubble(name, size, at=(0, 0, 0), mat=None, seed=1, count=8):
    """Broken chunks lying in a heap of about size (x, y, z), resting on at's z."""
    import random
    rnd = random.Random(seed)
    sx, sy, sz = size
    out = []
    for i in range(count):
        c = (rnd.uniform(0.25, 0.5) * sx, rnd.uniform(0.25, 0.5) * sy, rnd.uniform(0.3, 0.7) * sz)
        x = at[0] + rnd.uniform(-0.5, 0.5) * (sx - c[0])
        y = at[1] + rnd.uniform(-0.5, 0.5) * (sy - c[1])
        out.append(rock(f"{name}_{i}", c, (x, y, at[2] + c[2] * 0.4), (0, 0, rnd.uniform(0, 360)),
                        mat=mat, seed=seed * 13 + i, rough=0.2, detail=1))
    return out


def _apply(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)


# --------------------------------------------------------------------------
# Materials. Procedural, in object space (metres), baked to textures by
# finish(). kind is one of KINDS; colour and colour2 are hex strings.

KINDS = ("plastic", "foam", "metal", "painted", "rubber", "concrete", "wood", "stripes",
         "tiles", "panel", "brick", "rock", "grass", "dirt", "sand", "glow", "fabric", "rooftile")


def mat(name, colour, kind="plastic", colour2=None, rough=None, metal=None, scale=1.0, bump=1.0,
        axis="X", wear=0.0, glow=0.0):
    """A material. scale multiplies the pattern size (bigger = larger features).
    colour2 is the second colour for stripes, tiles (grout), brick (mortar), panel (seams),
    rock, grass, dirt and wood (the dark grain). wear (0 to 1) lightens worn edges.
    glow (0 to 5) makes it emissive in its colour (lamps, screens)."""
    if kind not in KINDS:
        raise ValueError(f"kind {kind!r} is not one of {KINDS}")
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / scale, 1 / scale, 1 / scale)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    co = mp.outputs["Vector"]
    c1 = hex_rgb(colour)
    c2 = hex_rgb(colour2) if colour2 else None
    defaults = {"plastic": (0.42, 0), "foam": (0.85, 0), "metal": (0.35, METAL_CAP), "painted": (0.5, 0.15),
                "rubber": (0.9, 0), "concrete": (0.92, 0), "wood": (0.7, 0), "stripes": (0.5, 0.1),
                "tiles": (0.55, 0), "panel": (0.45, 0.3), "brick": (0.9, 0), "rock": (0.88, 0),
                "grass": (0.95, 0), "dirt": (0.95, 0), "sand": (0.95, 0), "glow": (0.4, 0), "fabric": (0.95, 0),
                "rooftile": (0.5, 0.1)}
    r0, m0 = defaults[kind]
    bsdf.inputs["Roughness"].default_value = r0 if rough is None else rough
    bsdf.inputs["Metallic"].default_value = m0 if metal is None else metal

    def node(t, **kw):
        n = N.new(t)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def noise_tex(sc, detail=4, rough_=0.5):
        n = node("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = sc
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough_
        L.new(co, n.inputs["Vector"])
        return n

    def mix(fac_socket, a, b):
        mx = node("ShaderNodeMix", data_type="RGBA")
        L.new(fac_socket, mx.inputs[0])
        ins = [s for s in mx.inputs if s.type == "RGBA"]
        for s, v in zip(ins, (a, b)):
            if isinstance(v, tuple):
                s.default_value = v
            else:
                L.new(v, s)
        return [s for s in mx.outputs if s.type == "RGBA"][0]

    def ramp(fac_socket, stops):
        r = node("ShaderNodeValToRGB")
        L.new(fac_socket, r.inputs["Fac"])
        els = r.color_ramp.elements
        while len(els) > len(stops):
            els.remove(els[-1])
        while len(els) < len(stops):
            els.new(0.5)
        for e, (p, c) in zip(els, stops):
            e.position, e.color = p, c
        return r.outputs["Color"]

    def shade(c, f):
        return tuple(min(1, x * f) for x in c[:3]) + (1,)

    def bump_from(height_socket, strength, dist=0.02):
        b = node("ShaderNodeBump")
        b.inputs["Strength"].default_value = min(1, strength * bump)
        b.inputs["Distance"].default_value = dist
        L.new(height_socket, b.inputs["Height"])
        L.new(b.outputs["Normal"], bsdf.inputs["Normal"])

    colour_out = None
    if kind in ("plastic", "painted", "glow", "fabric"):
        n = noise_tex(18 if kind != "fabric" else 60, 3)
        colour_out = mix(n.outputs["Fac"], shade(c1, 0.93), shade(c1, 1.06))
        bump_from(noise_tex(60, 2).outputs["Fac"], 0.04 if kind != "fabric" else 0.25)
    elif kind == "foam":
        v = node("ShaderNodeTexVoronoi")
        v.inputs["Scale"].default_value = 70
        L.new(co, v.inputs["Vector"])
        colour_out = mix(ramp(v.outputs["Distance"], [(0, (0, 0, 0, 1)), (0.25, (1, 1, 1, 1))]), shade(c1, 0.78), c1)
        bump_from(v.outputs["Distance"], 0.35)
    elif kind == "metal":
        stretch = node("ShaderNodeMapping")
        stretch.inputs["Scale"].default_value = {"X": (0.05, 1, 1), "Y": (1, 0.05, 1), "Z": (1, 1, 0.05)}[axis]
        L.new(co, stretch.inputs["Vector"])
        n = node("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 120
        L.new(stretch.outputs["Vector"], n.inputs["Vector"])
        colour_out = mix(n.outputs["Fac"], shade(c1, 0.9), shade(c1, 1.08))
        bump_from(n.outputs["Fac"], 0.05)
    elif kind == "rubber":
        colour_out = mix(noise_tex(40).outputs["Fac"], shade(c1, 0.92), shade(c1, 1.05))
        bump_from(noise_tex(150, 2).outputs["Fac"], 0.1)
    elif kind in ("concrete", "sand", "dirt", "grass", "rock"):
        big = noise_tex({"concrete": 3, "sand": 6, "dirt": 4, "grass": 5, "rock": 2}[kind], 6, 0.6)
        fine = noise_tex({"concrete": 80, "sand": 200, "dirt": 60, "grass": 90, "rock": 25}[kind], 3)
        second = c2 or shade(c1, 0.7)
        colour_out = mix(big.outputs["Fac"], second, c1)
        colour_out = mix(fine.outputs["Fac"], shade(c1, 0.85), colour_out) if kind != "concrete" else colour_out
        if kind == "concrete":
            spots = ramp(fine.outputs["Fac"], [(0.62, (0, 0, 0, 1)), (0.7, (1, 1, 1, 1))])
            colour_out = mix(spots, colour_out, shade(c1, 0.8))
        if kind == "grass":
            blades = noise_tex(300, 1)
            colour_out = mix(blades.outputs["Fac"], shade(c1, 0.8), colour_out)
        hb = node("ShaderNodeMath", operation="ADD")
        L.new(big.outputs["Fac"], hb.inputs[0])
        L.new(fine.outputs["Fac"], hb.inputs[1])
        bump_from(hb.outputs[0], {"concrete": 0.15, "sand": 0.15, "dirt": 0.3, "grass": 0.3, "rock": 0.6}[kind], 0.05)
    elif kind == "wood":
        # Rings round the axis: the grain runs along it on every face.
        w = node("ShaderNodeTexWave", wave_type="RINGS", rings_direction=axis)
        w.inputs["Scale"].default_value = 9
        w.inputs["Distortion"].default_value = 3
        w.inputs["Detail"].default_value = 2
        L.new(co, w.inputs["Vector"])
        colour_out = mix(w.outputs["Fac"], c2 or shade(c1, 0.82), c1)
        bump_from(w.outputs["Fac"], 0.03)
    elif kind == "rooftile":
        # Clay roof tiles: rounded channels 0.28 m apart along axis (the eave line),
        # and a dark course line every 0.35 m of height, so courses stay level on any slope.
        sep = node("ShaderNodeSeparateXYZ")
        L.new(co, sep.inputs["Vector"])
        dv = node("ShaderNodeMath", operation="MULTIPLY")
        dv.inputs[1].default_value = 2 * math.pi / 0.28
        L.new(sep.outputs[axis], dv.inputs[0])
        sn = node("ShaderNodeMath", operation="SINE")
        L.new(dv.outputs[0], sn.inputs[0])
        rib = node("ShaderNodeMapRange")
        rib.inputs["From Min"].default_value = -1
        L.new(sn.outputs[0], rib.inputs["Value"])
        dz = node("ShaderNodeMath", operation="DIVIDE")
        dz.inputs[1].default_value = 0.35
        L.new(sep.outputs["Z"], dz.inputs[0])
        fr = node("ShaderNodeMath", operation="FRACT")
        L.new(dz.outputs[0], fr.inputs[0])
        course = node("ShaderNodeMath", operation="LESS_THAN")
        course.inputs[1].default_value = 0.1
        L.new(fr.outputs[0], course.inputs[0])
        colour_out = mix(rib.outputs["Result"], shade(c1, 0.8), shade(c1, 1.08))
        colour_out = mix(course.outputs[0], colour_out, c2 or shade(c1, 0.55))
        h = node("ShaderNodeMath", operation="SUBTRACT")
        L.new(rib.outputs["Result"], h.inputs[0])
        L.new(course.outputs[0], h.inputs[1])
        bump_from(h.outputs[0], 0.5, 0.03)
    elif kind in ("stripes", "tiles", "panel", "brick"):
        if kind == "stripes":
            # Diagonal bands: hazard stripes, 0.2 m wide at scale 1.
            sep = node("ShaderNodeSeparateXYZ")
            L.new(co, sep.inputs["Vector"])
            add = node("ShaderNodeMath", operation="ADD")
            a1, a2 = {"X": ("Y", "Z"), "Y": ("X", "Z"), "Z": ("X", "Y")}[axis]
            L.new(sep.outputs[a1], add.inputs[0])
            L.new(sep.outputs[a2], add.inputs[1])
            mul = node("ShaderNodeMath", operation="MULTIPLY")
            mul.inputs[1].default_value = 2.5
            L.new(add.outputs[0], mul.inputs[0])
            fr = node("ShaderNodeMath", operation="FRACT")
            L.new(mul.outputs[0], fr.inputs[0])
            st = node("ShaderNodeMath", operation="GREATER_THAN")
            st.inputs[1].default_value = 0.5
            L.new(fr.outputs[0], st.inputs[0])
            colour_out = mix(st.outputs[0], c1, c2 or hex_rgb(INK))
            bump_from(noise_tex(60, 2).outputs["Fac"], 0.04)
        elif kind == "brick":
            b = node("ShaderNodeTexBrick")
            b.inputs["Scale"].default_value = 4
            b.inputs["Mortar Size"].default_value = 0.015
            b.inputs["Color1"].default_value = c1
            b.inputs["Color2"].default_value = shade(c1, 0.85)
            b.inputs["Mortar"].default_value = c2 or hex_rgb(CONCRETE_L)
            # Brick reads x and y: feed it (x + y, z) so courses run level on every wall.
            sep = node("ShaderNodeSeparateXYZ")
            L.new(co, sep.inputs["Vector"])
            xy = node("ShaderNodeMath", operation="ADD")
            L.new(sep.outputs["X"], xy.inputs[0])
            L.new(sep.outputs["Y"], xy.inputs[1])
            cmb = node("ShaderNodeCombineXYZ")
            L.new(xy.outputs[0], cmb.inputs["X"])
            L.new(sep.outputs["Z"], cmb.inputs["Y"])
            L.new(cmb.outputs["Vector"], b.inputs["Vector"])
            colour_out = b.outputs["Color"]
            bump_from(b.outputs["Fac"], -0.5)
        else:
            # A grid of lines on every axis: tiles 0.5 m, panels 1 m at scale 1.
            cell = 0.5 if kind == "tiles" else 1.0
            line = 0.012 if kind == "tiles" else 0.008
            grid = None
            for ax in "XYZ":
                sep = node("ShaderNodeSeparateXYZ")
                L.new(co, sep.inputs["Vector"])
                dv = node("ShaderNodeMath", operation="DIVIDE")
                dv.inputs[1].default_value = cell
                L.new(sep.outputs[ax], dv.inputs[0])
                fr = node("ShaderNodeMath", operation="PINGPONG")
                fr.inputs[1].default_value = 0.5
                L.new(dv.outputs[0], fr.inputs[0])
                lt = node("ShaderNodeMath", operation="LESS_THAN")
                lt.inputs[1].default_value = line / cell
                L.new(fr.outputs[0], lt.inputs[0])
                if grid is None:
                    grid = lt.outputs[0]
                else:
                    mx = node("ShaderNodeMath", operation="MAXIMUM")
                    L.new(grid, mx.inputs[0])
                    L.new(lt.outputs[0], mx.inputs[1])
                    grid = mx.outputs[0]
            base = mix(noise_tex(8, 3).outputs["Fac"], shade(c1, 0.94), shade(c1, 1.04))
            colour_out = mix(grid, base, c2 or shade(c1, 0.6))
            inv = node("ShaderNodeMath", operation="SUBTRACT")
            inv.inputs[0].default_value = 1
            L.new(grid, inv.inputs[1])
            bump_from(inv.outputs[0], 0.35, 0.01)
    if wear > 0:
        geo = node("ShaderNodeNewGeometry")
        edge = ramp(geo.outputs["Pointiness"], [(0.5, (0, 0, 0, 1)), (0.56, (1, 1, 1, 1))])
        sep = node("ShaderNodeSeparateColor")
        L.new(edge, sep.inputs["Color"])
        k = node("ShaderNodeMath", operation="MULTIPLY")
        k.inputs[1].default_value = wear
        L.new(sep.outputs[0], k.inputs[0])
        colour_out = mix(k.outputs[0], colour_out, shade(c1, 1.35))
    L.new(colour_out, bsdf.inputs["Base Color"])
    if kind == "glow" or glow > 0:
        bsdf.inputs["Emission Color"].default_value = c1
        bsdf.inputs["Emission Strength"].default_value = glow or 2.0
    m["kit_kind"] = kind
    _mats[name] = m
    return m


# --------------------------------------------------------------------------
# Finish: join, unwrap, bake, export, preview.


def _join(name):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    mats = []
    for ob in _parts:
        if ob.name not in bpy.data.objects or ob.type != "MESH":
            continue
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        me.transform(ob.matrix_world)
        if ob.matrix_world.determinant() < 0:
            me.flip_normals()
        remap = []
        for m in me.materials:
            if m not in mats:
                mats.append(m)
            remap.append(mats.index(m))
        start = len(bm.faces)
        bm.from_mesh(me)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[start:]:
            f.material_index = remap[f.material_index] if remap else 0
        bpy.data.meshes.remove(me)
    for ob in list(_parts):
        if ob.name in bpy.data.objects:
            bpy.data.objects.remove(ob, do_unlink=True)
    # Shade again on the joined mesh: a boolean cut leaves faces smooth across
    # what should be hard corners, which streaks a flat wall.
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < 40 * DEG
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _bottom_centre(ob):
    vs = [v.co for v in ob.data.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    shift = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    ob.data.transform(Matrix.Translation(-shift))
    return hi - lo


def _ctx(ob):
    return bpy.context.temp_override(active_object=ob, object=ob, selected_objects=[ob],
                                     selected_editable_objects=[ob], view_layer=bpy.context.view_layer)


def _unwrap(ob):
    for o in bpy.context.scene.objects:
        if o is not None:
            o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    with _ctx(ob):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=66 * DEG, island_margin=0.01, area_weight=0.0, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
        bpy.ops.object.mode_set(mode="OBJECT")


def _image(name, size, non_colour=False):
    img = bpy.data.images.new(name, size, size, alpha=False, float_buffer=non_colour)
    if non_colour:
        img.colorspace_settings.name = "Non-Color"
    return img


def _bake(ob, img, bake_type, **kw):
    for m in ob.data.materials:
        nt = m.node_tree
        tn = nt.nodes.get("kit_bake") or nt.nodes.new("ShaderNodeTexImage")
        tn.name = "kit_bake"
        tn.image = img
        nt.nodes.active = tn
    with _ctx(ob):
        bpy.ops.object.bake(type=bake_type, margin=6, use_clear=True, **kw)


def _emit_swap(ob, socket_name):
    """Route a Principled input to an emission output so EMIT can bake it. Returns an undo list."""
    undo = []
    for m in ob.data.materials:
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        out = nt.nodes["Material Output"]
        old = out.inputs["Surface"].links[0].from_socket
        em = nt.nodes.new("ShaderNodeEmission")
        src = bsdf.inputs[socket_name]
        if src.links:
            nt.links.new(src.links[0].from_socket, em.inputs["Color"])
        else:
            v = src.default_value
            em.inputs["Color"].default_value = tuple(v)[:3] + (1,) if hasattr(v, "__len__") else (v, v, v, 1)
        if socket_name == "Emission Color":
            s = bsdf.inputs["Emission Strength"].default_value
            em.inputs["Strength"].default_value = 1.0 if s > 0 else 0.0
        nt.links.new(em.outputs[0], out.inputs["Surface"])
        undo.append((nt, em, old, out))
    return undo


def _emit_restore(undo):
    for nt, em, old, out in undo:
        nt.links.new(old, out.inputs["Surface"])
        nt.nodes.remove(em)


def _bake_all(ob, size):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 4
    sc.cycles.use_denoising = False
    try:
        sc.cycles.device = "GPU"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
    except Exception:
        sc.cycles.device = "CPU"
    half = max(256, size // 2)
    base = _image(f"{ob.name}_base", size)
    _bake(ob, base, "DIFFUSE", pass_filter={"COLOR"})
    rough = _image(f"{ob.name}_rough", half, True)
    _bake(ob, rough, "ROUGHNESS")
    undo = _emit_swap(ob, "Metallic")
    metal = _image(f"{ob.name}_metal", half, True)
    _bake(ob, metal, "EMIT")
    _emit_restore(undo)
    normal = _image(f"{ob.name}_normal", half, True)
    _bake(ob, normal, "NORMAL", normal_space="TANGENT")
    emit = None
    if any(m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value > 0 for m in ob.data.materials):
        undo = _emit_swap(ob, "Emission Color")
        emit = _image(f"{ob.name}_emit", half)
        _bake(ob, emit, "EMIT")
        _emit_restore(undo)
    # Pack occlusion (1), roughness and metal into one image, as glTF reads it.
    import numpy as np
    r = np.empty(half * half * 4, dtype=np.float32)
    mt = np.empty(half * half * 4, dtype=np.float32)
    rough.pixels.foreach_get(r)
    metal.pixels.foreach_get(mt)
    orm = np.ones(half * half * 4, dtype=np.float32)
    orm[1::4] = r[0::4]
    # Capped: the game has no environment map in a level without a sky, and
    # fully metallic parts then draw nearly black.
    orm[2::4] = np.minimum(mt[0::4], METAL_CAP)
    orm_img = _image(f"{ob.name}_orm", half, True)
    orm_img.pixels.foreach_set(orm)
    return base, orm_img, normal, emit


def _baked_material(name, base, orm, normal, emit):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    tb = N.new("ShaderNodeTexImage")
    tb.image = base
    L.new(tb.outputs["Color"], bsdf.inputs["Base Color"])
    to = N.new("ShaderNodeTexImage")
    to.image = orm
    sep = N.new("ShaderNodeSeparateColor")
    L.new(to.outputs["Color"], sep.inputs["Color"])
    L.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    L.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    tn = N.new("ShaderNodeTexImage")
    tn.image = normal
    nm = N.new("ShaderNodeNormalMap")
    L.new(tn.outputs["Color"], nm.inputs["Color"])
    L.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if emit is not None:
        te = N.new("ShaderNodeTexImage")
        te.image = emit
        L.new(te.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.0
    return m


def _save_images(images, folder):
    folder.mkdir(parents=True, exist_ok=True)
    for img in images:
        if img is None:
            continue
        img.filepath_raw = str(folder / f"{img.name}.png")
        img.file_format = "PNG"
        img.save()


def catalog():
    return json.loads(CATALOG.read_text())


def entry(asset_id):
    for e in catalog()["assets"]:
        if e["id"] == asset_id:
            return e
    raise KeyError(f"{asset_id} is not in art/props/catalog.json")


def finish(asset_id, size_class="medium", target=None):
    """Join, bake, export and preview. Returns a stats dict (also written to stats.json)."""
    tris_cap, tex, bytes_cap = SIZE_CLASSES[size_class]
    t0 = time.time()
    ob = _join(asset_id)
    dims = _bottom_centre(ob)
    ob.data.validate()
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    warnings = []
    if tris > tris_cap:
        warnings.append(f"{tris} triangles is over the {size_class} budget of {tris_cap}")
    if target:
        for axis, want, got in zip("xyz", target, dims):
            if want and abs(got - want) > max(0.1, want * 0.2):
                warnings.append(f"{axis} size {got:.2f} m, the catalogue asks about {want} m")
    _unwrap(ob)
    base, orm, normal, emit = _bake_all(ob, tex)
    work = HERE / asset_id / ".bake"
    _save_images([base, orm, normal, emit], work)
    ob.data.materials.clear()
    ob.data.materials.append(_baked_material(f"{asset_id}_baked", base, orm, normal, emit))
    OUT.mkdir(parents=True, exist_ok=True)
    glb = OUT / f"{asset_id}.glb"
    for o in bpy.context.scene.objects:
        if o is not None:
            o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob
    with _ctx(ob):
        bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", use_selection=True,
                                  export_image_format="JPEG", export_jpeg_quality=86,
                                  export_materials="EXPORT", export_cameras=False, export_lights=False,
                                  export_animations=False, export_apply=True, export_yup=True)
    size = glb.stat().st_size
    if size > bytes_cap:
        warnings.append(f"GLB is {size} bytes, over the {size_class} cap of {bytes_cap}")
    preview(asset_id, ob)
    stats = {"id": asset_id, "tris": tris, "size_m": [round(d, 3) for d in dims], "glb_bytes": size,
             "texture": tex, "materials_before_bake": len(_mats), "seconds": round(time.time() - t0, 1),
             "warnings": warnings}
    (HERE / asset_id / "stats.json").write_text(json.dumps(stats, indent=1) + "\n")
    return stats


def _look_from(cam, target, azimuth, elevation, dist):
    a, e = azimuth * DEG, elevation * DEG
    cam.location = target + Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))) * dist
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()


def preview(asset_id, ob=None):
    """Render the exported GLB (as the game will load it): two views with a 1.75 m person, and a thumbnail."""
    import numpy as np
    sc = bpy.context.scene
    hidden = [o for o in sc.objects if not o.hide_render]
    for o in hidden:
        o.hide_render = True
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(OUT / f"{asset_id}.glb"))
    imported = [o for o in bpy.data.objects if o not in before]
    lo = Vector((1e9, 1e9, 1e9))
    hi = -lo
    for o in imported:
        if o.type == "MESH":
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                lo = Vector(map(min, lo, w))
                hi = Vector(map(max, hi, w))
    centre = (lo + hi) / 2
    radius = max((hi - lo).length / 2, 0.3)
    person = []
    pm = bpy.data.materials.new("kit_person")
    pm.diffuse_color = (0.25, 0.25, 0.3, 1)
    pm.use_nodes = True
    pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.07, 1)
    px = hi.x + 0.6
    for nm, r, h, z in (("kit_body", 0.22, 1.2, 0.6), ("kit_head", 0.13, 0.26, 1.55)):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=h)
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(pm)
        p = bpy.data.objects.new(nm, me)
        p.location = (px, centre.y, z)
        sc.collection.objects.link(p)
        person.append(p)
    cam_data = bpy.data.cameras.new("kit_cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("kit_cam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sun = bpy.data.objects.new("kit_sun", bpy.data.lights.new("kit_sun", "SUN"))
    sun.data.energy = 3.0
    sun.rotation_euler = (50 * DEG, 10 * DEG, 30 * DEG)
    sc.collection.objects.link(sun)
    world = sc.world or bpy.data.worlds.new("kit_world")
    sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.58, 0.62, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 640, 480
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    folder = HERE / asset_id
    folder.mkdir(parents=True, exist_ok=True)
    # Frame the model and the person together, from the bounding sphere and
    # the camera's narrower (vertical) field of view.
    ulo = Vector((min(lo.x, px - 0.25), lo.y, min(lo.z, 0)))
    uhi = Vector((max(hi.x, px + 0.25), hi.y, max(hi.z, 1.7)))
    ucentre = (ulo + uhi) / 2
    urad = (uhi - ulo).length / 2
    vfov = 2 * math.atan(36 * 480 / 640 / 2 / cam_data.lens)
    shots = []
    for i, (az, el) in enumerate(((35, 22), (215, 28))):
        _look_from(cam, ucentre, az, el, urad / math.sin(vfov / 2) * 1.12)
        path = folder / f".view{i}.png"
        sc.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        shots.append(path)
    # Side by side into preview.png.
    imgs = [bpy.data.images.load(str(p)) for p in shots]
    w, h = 640, 480
    out = np.zeros((h, w * 2, 4), dtype=np.float32)
    for i, im in enumerate(imgs):
        px_ = np.empty(w * h * 4, dtype=np.float32)
        im.pixels.foreach_get(px_)
        out[:, i * w:(i + 1) * w, :] = px_.reshape(h, w, 4)
    sheet = bpy.data.images.new(f"{asset_id}_preview", w * 2, h, alpha=False)
    sheet.pixels.foreach_set(out.ravel())
    sheet.filepath_raw = str(folder / "preview.png")
    sheet.file_format = "PNG"
    sheet.save()
    for im in imgs + [sheet]:
        bpy.data.images.remove(im)
    for p in shots:
        p.unlink()
    # Thumbnail for the map builder: no person, transparent.
    for p in person:
        p.hide_render = True
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = 192
    _look_from(cam, centre, 35, 22, radius / math.sin(vfov / 2) * 1.0)
    THUMBS.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(THUMBS / f"{asset_id}.png")
    bpy.ops.render.render(write_still=True)
    sc.render.film_transparent = False
    for o in imported + person + [cam, sun]:
        bpy.data.objects.remove(o, do_unlink=True)
    for o in hidden:
        if o.name in bpy.data.objects:
            o.hide_render = False
    return str(folder / "preview.png")


def _build(asset_id):
    reset()
    path = HERE / asset_id / "build.py"
    ns = {"__file__": str(path), "__name__": f"props_{asset_id.replace('-', '_')}"}
    exec(compile(path.read_text(), str(path), "exec"), ns)
    ns["build"](sys.modules[__name__])
    if not _parts:
        raise RuntimeError("build(k) made no parts")


def dry(asset_id):
    """Build without baking or exporting, and report every part's box in metres, so the
    layout can be checked as numbers: lo and hi corners, before the origin is moved."""
    e = entry(asset_id)
    _build(asset_id)
    bpy.context.view_layer.update()
    lines, tris = [], 0
    lo_all = Vector((1e9, 1e9, 1e9))
    hi_all = -lo_all
    for ob in _parts:
        pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        lo_all, hi_all = Vector(map(min, lo_all, lo)), Vector(map(max, hi_all, hi))
        t = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        tris += t
        mats = ",".join(m.name for m in ob.data.materials)
        lines.append(f"{ob.name:<18} lo({lo.x:+.2f},{lo.y:+.2f},{lo.z:+.2f}) hi({hi.x:+.2f},{hi.y:+.2f},{hi.z:+.2f}) {t} tris [{mats}]")
    size = hi_all - lo_all
    cap = SIZE_CLASSES[e.get("class", "medium")][0]
    lines.append(f"TOTAL {len(_parts)} parts, {tris} tris (budget {cap}), size x {size.x:.2f} y {size.y:.2f} z {size.z:.2f} m, catalogue size {e.get('size')}")
    lines.append("Remember: +Y is the FRONT. The bottom should be at z 0.")
    return "\n".join(lines)


def run(asset_id):
    """Rebuild one asset from its build.py. Returns its stats as a JSON string."""
    e = entry(asset_id)
    _build(asset_id)
    stats = finish(asset_id, e.get("class", "medium"), e.get("size"))
    return json.dumps(stats)


if __name__ == "__main__" and "--" in sys.argv:
    sys.modules.setdefault("kit", sys.modules[__name__])
    for aid in sys.argv[sys.argv.index("--") + 1:]:
        try:
            print("KIT", run(aid), flush=True)
        except Exception as ex:  # report and go on with the next id
            import traceback
            traceback.print_exc()
            print("KIT_FAIL", aid, ex, flush=True)
