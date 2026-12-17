"""Build B09 railgun from the written brief, export GLB, render views."""
from pathlib import Path
import math
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "public" / "models" / "blasters"
RENDER_DIR = ROOT / "art" / "blasters" / "B09" / "renders"
GLB_PATH = OUT_DIR / "B09.glb"

# Colours from the brief (Paul may change them).
WHITE = "#f3ead8"
CHARCOAL = "#2b2d33"
CYAN = "#2ec4ff"
ORANGE = "#ff7a1a"
YELLOW = "#ffd23f"
BACKGROUND = (0.72, 0.72, 0.72, 1.0)
ROUGHNESS = 0.4
BEVEL = 0.003
SMALL_BEVEL = 0.001

# Blender axes: +Y forward (the muzzle), +Z up, +X to the right. Origin at
# the top of the grip. Metres, true size.
REC_BACK, REC_FRONT = -0.090, 0.200
REC_BOTTOM, REC_TOP, REC_W = 0.030, 0.125, 0.068
# Two rails, stacked, with open air between them. The round leaves from the
# middle of that gap (z = 0.085).
RAIL_Y0, RAIL_Y1 = 0.150, 0.655
RAIL_X, RAIL_H = 0.030, 0.018
RAIL_ZHI, RAIL_ZLO = 0.115, 0.055
COIL_YS = (0.255, 0.355, 0.455, 0.555)
COIL_THICK = 0.034
# (outer half width, outer bottom, outer top) shrinking toward the muzzle.
COIL_OUTER = ((0.048, 0.006, 0.164), (0.044, 0.010, 0.160),
              (0.040, 0.014, 0.156), (0.036, 0.018, 0.152))
COIL_INNER_X, COIL_INNER_LO, COIL_INNER_HI = 0.022, 0.036, 0.134
BUMPER_Y0, BUMPER_Y1 = 0.655, 0.690
MUZZLE_Z = 0.085
MUZZLE_Y = 0.705

GRIP_H, GRIP_D, GRIP_W = 0.100, 0.045, 0.032
GRIP_ANGLE = math.radians(15)
GRIP_CORNER = 0.009
GUARD_W = 0.024
TRIGGER_H, TRIGGER_D, TRIGGER_W = 0.025, 0.012, 0.008
TRIGGER_ORIGIN = (0.0, 0.022, 0.030)

PUMP_Y, PUMP_W, PUMP_D, PUMP_L = 0.400, 0.032, 0.048, 0.075
MAG_Y0, MAG_Y1, MAG_W, MAG_Z0, MAG_Z1 = 0.065, 0.125, 0.046, -0.065, 0.030

RESOLUTION = (1280, 720)
ORTHO_SCALE = 0.82
EYE_CAMERA_LOC = (-0.42, -0.45, 0.23)
EYE_CAMERA_LENS = 50
LIGHT_ENERGY = (26.0, 19.0, 22.0)
LIGHT_SIZE = 0.9


def rgba(hex_colour, alpha=1.0):
    h = hex_colour.lstrip("#")
    srgb = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    linear = tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
                   for c in srgb)
    return linear + (alpha,)


def material(name, colour, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba(colour, alpha)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = rgba(colour, alpha)
    bsdf.inputs["Roughness"].default_value = ROUGHNESS
    bsdf.inputs["Alpha"].default_value = alpha
    if alpha < 1.0:
        mat.surface_render_method = "DITHERED"
    return mat


def activate(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def apply_modifier(obj, mod):
    activate(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)


def bevel(obj, width=BEVEL, segments=2):
    if width:
        mod = obj.modifiers.new("Soft toy edges", "BEVEL")
        mod.width = width
        mod.segments = segments
        apply_modifier(obj, mod)
        normal = obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
        normal.keep_sharp = True
        apply_modifier(obj, normal)
    return obj


def mesh_object(name, vertices, faces, mat):
    mesh = bpy.data.meshes.new(name + " mesh")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def box(name, loc, dims, mat, edge=BEVEL):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    return bevel(obj, edge)


def profile(name, points, width, mat, edge=BEVEL):
    count = len(points)
    vertices = [(x, y, z) for x in (-width / 2, width / 2) for y, z in points]
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    faces += [(i, (i + 1) % count, (i + 1) % count + count, i + count)
              for i in range(count)]
    return bevel(mesh_object(name, vertices, faces, mat), edge)


def cylinder(name, loc, radius, depth, mat, vertices=24, edge=SMALL_BEVEL,
             axis="Y"):
    rotation = (math.pi / 2, 0, 0) if axis == "Y" else (0, math.pi / 2, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius,
                                        depth=depth, location=loc,
                                        rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    return bevel(obj, edge, 1)


def join_at(objects, name, origin):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = name
    bpy.context.scene.cursor.location = origin
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    return obj


def parent_keep_world(obj, parent):
    bpy.context.view_layer.update()
    world = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = world


def cut(obj, cutter):
    mod = obj.modifiers.new("Cut", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutter
    apply_modifier(obj, mod)
    bpy.data.objects.remove(cutter, do_unlink=True)


def rounded_grip(mat):
    ring_specs = [
        (0.045, 0.78), (0.043, 0.93), (0.040, 1.0),
        (0.032, 1.0), (0.020, 1.025), (0.005, 1.055),
        (-0.010, 1.06), (-0.025, 1.03), (-0.040, 1.0),
        (-0.049, 1.08), (-0.052, 1.04), (0.045 - GRIP_H, 0.82),
    ]
    corner_segments = 8
    count = corner_segments * 4
    vertices = []
    for z, scale in ring_specs:
        half_x = GRIP_W * scale / 2
        half_y = GRIP_D * scale / 2
        radius = GRIP_CORNER * scale
        centre_y = -GRIP_D / 2 - math.tan(GRIP_ANGLE) * (0.045 - z)
        corners = [
            (half_x - radius, half_y - radius, 0),
            (-half_x + radius, half_y - radius, 90),
            (-half_x + radius, -half_y + radius, 180),
            (half_x - radius, -half_y + radius, 270),
        ]
        for cx, cy, start in corners:
            for i in range(corner_segments):
                angle = math.radians(start + 90 * i / corner_segments)
                vertices.append((cx + radius * math.cos(angle),
                                 centre_y + cy + radius * math.sin(angle), z))
    faces = [tuple(range(count))]
    for ring in range(len(ring_specs) - 1):
        upper, lower = ring * count, (ring + 1) * count
        for i in range(count):
            j = (i + 1) % count
            faces.append((upper + i, lower + i, lower + j, upper + j))
    faces.append(tuple(reversed(range((len(ring_specs) - 1) * count,
                                      len(ring_specs) * count))))
    obj = mesh_object("Smooth rounded grip", vertices, faces, mat)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def coil_ring(name, y, outer, mat):
    half_x, z_low, z_high = outer
    z_mid = (z_low + z_high) / 2
    outer_box = box(name, (0, y, z_mid),
                    (half_x * 2, COIL_THICK, z_high - z_low), mat, 0)
    cut(outer_box, box(name + " hole", (0, y, (COIL_INNER_LO + COIL_INNER_HI) / 2),
                       (COIL_INNER_X * 2, COIL_THICK + 0.02,
                        COIL_INNER_HI - COIL_INNER_LO), mat, 0))
    return bevel(outer_box, 0.007, 3)


def build_model():
    white = material("Warm white body", WHITE)
    charcoal = material("Charcoal rails", CHARCOAL)
    cyan = material("Bright cyan coils", CYAN)
    orange = material("Orange bumper", ORANGE)
    yellow = material("Foam yellow rounds", YELLOW)
    static = []

    # Chunky receiver, rounded at the back, with a charcoal underside panel.
    rec_points = [
        (REC_BACK + 0.012, REC_BOTTOM), (REC_FRONT, REC_BOTTOM),
        (REC_FRONT, REC_TOP), (REC_BACK + 0.020, REC_TOP),
        (REC_BACK, REC_TOP - 0.020), (REC_BACK, REC_BOTTOM + 0.012),
    ]
    static.append(profile("Receiver", rec_points, REC_W, white, 0.005))
    static.append(box("Receiver belly", (0, 0.095, REC_BOTTOM + 0.006),
                      (REC_W - 0.010, 0.235, 0.014), charcoal, 0.002))
    static.append(box("Receiver side panel", (REC_W / 2 + 0.001, 0.060, 0.078),
                      (0.004, 0.130, 0.036), charcoal, 0.0015))
    static.append(box("Receiver side panel", (-REC_W / 2 - 0.001, 0.060, 0.078),
                      (0.004, 0.130, 0.036), charcoal, 0.0015))
    static.append(box("Receiver front block", (0, 0.185, 0.080),
                      (REC_W + 0.006, 0.040, 0.070), cyan, 0.005))
    static.append(box("Top spine", (0, 0.035, REC_TOP + 0.005),
                      (0.030, 0.220, 0.012), charcoal, 0.003))
    static.append(box("Rear sight", (0, -0.052, REC_TOP + 0.012),
                      (0.034, 0.020, 0.018), cyan, 0.004))

    # Two long charcoal rails, one above the other, with open air between.
    rail_len = RAIL_Y1 - RAIL_Y0
    static.append(box("Upper rail", (0, (RAIL_Y0 + RAIL_Y1) / 2, RAIL_ZHI),
                      (RAIL_X, rail_len, RAIL_H), charcoal, 0.006))
    static.append(box("Lower rail", (0, (RAIL_Y0 + RAIL_Y1) / 2, RAIL_ZLO),
                      (RAIL_X, rail_len, RAIL_H), charcoal, 0.006))
    for z in (RAIL_ZHI, RAIL_ZLO):
        static.append(cylinder("Rail cap", (0, RAIL_Y1, z), RAIL_X / 2,
                               RAIL_H, charcoal, 20, 0.002, "X"))

    # Chunky cyan coil clamps, shrinking toward the muzzle.
    for i, (y, outer) in enumerate(zip(COIL_YS, COIL_OUTER)):
        static.append(coil_ring("Coil clamp " + str(i + 1), y, outer, cyan))

    # Soft blunt orange foam bumper at the muzzle, spanning the rails, with
    # the bore in the middle of the gap.
    bumper = box("Foam muzzle bumper", (0, (BUMPER_Y0 + BUMPER_Y1) / 2, MUZZLE_Z),
                 (0.080, BUMPER_Y1 - BUMPER_Y0, 0.120), orange, 0)
    cut(bumper, cylinder("Bumper bore", (0, (BUMPER_Y0 + BUMPER_Y1) / 2, MUZZLE_Z),
                         0.022, 0.090, orange, 24, 0, "Y"))
    static.append(bevel(bumper, 0.012, 3))

    # Grip, guard and the static half of the pump rod.
    static.append(rounded_grip(charcoal))
    guard_outer = [(-0.006, 0.020), (0.006, 0.000), (0.040, 0.000),
                   (0.055, 0.014), (0.057, 0.030), (0.050, 0.038),
                   (0.000, 0.036)]
    guard_inner = [(0.004, 0.020), (0.012, 0.008), (0.040, 0.008),
                   (0.050, 0.018), (0.051, 0.028), (0.047, 0.033),
                   (0.008, 0.031)]
    guard = profile("Trigger guard", guard_outer, GUARD_W, charcoal)
    cut(guard, profile("Guard opening", guard_inner, GUARD_W + 0.02, charcoal, 0))
    bevel(guard, 0.0006, 2)
    static.append(guard)

    # Orange trigger, origin at its top pivot.
    trigger_points = []
    for i in range(9):
        t = i / 8
        front_y = 0.005 - 0.020 * t * (1 - t) + 0.001 * t ** 3
        trigger_points.append((front_y, TRIGGER_H * t))
    for i in reversed(range(9)):
        t = i / 8
        front_y = 0.005 - 0.020 * t * (1 - t) + 0.001 * t ** 3
        trigger_points.append((front_y - TRIGGER_D / 2, TRIGGER_H * t))
    trigger = profile("trigger", trigger_points, TRIGGER_W, orange, SMALL_BEVEL)
    trigger.location = TRIGGER_ORIGIN
    trigger.rotation_euler.y = math.pi

    # Pump: a charcoal sleeve and foregrip hanging under the lower rail.
    sleeve = cylinder("Pump sleeve", (0, PUMP_Y, RAIL_ZLO),
                      0.016, 0.052, charcoal, 24, SMALL_BEVEL, "Y")
    handle = box("Pump handle", (0, PUMP_Y, RAIL_ZLO - 0.012 - PUMP_L / 2),
                 (PUMP_W, PUMP_D, PUMP_L), charcoal, 0.010)
    pump_parts = [sleeve, handle]
    for i in range(2):
        pump_parts.append(box("Handle rib", (0, PUMP_Y + PUMP_D / 2 + 0.001,
                                             RAIL_ZLO - 0.030 - i * 0.026),
                              (PUMP_W - 0.008, 0.005, 0.008), cyan, SMALL_BEVEL))
    pump = join_at(pump_parts, "pump", (0, PUMP_Y, RAIL_ZLO))
    activate(pump)
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")

    # Small box magazine, 3 fat yellow rounds behind a slot on each side.
    mag_len = MAG_Y1 - MAG_Y0
    mag_mid = (MAG_Y0 + MAG_Y1) / 2
    mag_body = box("Magazine", (0, mag_mid, (MAG_Z0 + MAG_Z1) / 2),
                   (MAG_W, mag_len, MAG_Z1 - MAG_Z0), charcoal, 0.004)
    cut(mag_body, box("Magazine slot", (0, mag_mid, -0.013),
                      (MAG_W + 0.02, 0.040, 0.076), charcoal, 0))
    mag_parts = [mag_body, box("Magazine base", (0, mag_mid, MAG_Z0),
                               (MAG_W + 0.004, mag_len + 0.004, 0.010),
                               cyan, 0.003)]
    for z in (-0.042, -0.013, 0.016):
        mag_parts.append(cylinder("Fat round", (0, mag_mid, z), 0.013,
                                  MAG_W - 0.004, yellow, 20, 0.002, "X"))
    mag = join_at(mag_parts, "mag", (0, mag_mid, (MAG_Z0 + MAG_Z1) / 2))
    activate(mag)
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")

    for obj in static:
        if obj.name != "Smooth rounded grip":
            while obj.data.uv_layers:
                obj.data.uv_layers.remove(obj.data.uv_layers[0])
    body = join_at(static, "body", (0, 0, 0))
    for part in (pump, trigger, mag):
        parent_keep_world(part, body)

    muzzle = bpy.data.objects.new("muzzle_1", None)
    bpy.context.collection.objects.link(muzzle)
    muzzle.location = (0, MUZZLE_Y, MUZZLE_Z)
    muzzle.empty_display_size = 0.01
    parent_keep_world(muzzle, body)
    return body, pump, trigger, mag


def point_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def add_camera(name, loc, target=None, ortho=True):
    data = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    if target is None:
        obj.rotation_euler = (0, 0, 0)
    else:
        point_at(obj, target)
    data.clip_start = 0.005
    data.clip_end = 100
    if ortho:
        data.type = "ORTHO"
        data.ortho_scale = ORTHO_SCALE
    else:
        data.lens = EYE_CAMERA_LENS
    return obj


def area_light(name, loc, energy, target):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = LIGHT_SIZE
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    point_at(obj, target)


def render_views():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = RESOLUTION
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    world = bpy.data.worlds.new("Light grey studio")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = BACKGROUND
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
    scene.world = world
    target = (0, 0.30, 0.08)
    area_light("Key softbox", (0.8, 0.5, 1.1), LIGHT_ENERGY[0], target)
    area_light("Fill softbox", (-0.9, 0.2, 0.5), LIGHT_ENERGY[1], target)
    area_light("Rear softbox", (0.1, -0.9, 0.8), LIGHT_ENERGY[2], target)

    views = [
        ("side", add_camera("Side camera", (1.4, 0.30, 0.08), target)),
        ("three-quarter", add_camera("Three quarter camera", (0.9, 1.0, 0.6), target)),
        ("top", add_camera("Top camera", (0, 0.25, 1.4))),
    ]
    views[2][1].rotation_euler.z = math.pi / 2
    eye = add_camera("First person camera", EYE_CAMERA_LOC, ortho=False)
    point_at(eye, (0.00, 0.35, 0.07))
    views.append(("first-person", eye))
    for name, camera in views:
        scene.camera = camera
        scene.render.filepath = str(RENDER_DIR / (name + ".png"))
        bpy.ops.render.render(write_still=True)
        print("Rendered", scene.render.filepath)

    cam = add_camera("Muzzle closeup", (0.30, 0.95, 0.12), (0, 0.63, 0.09), ortho=False)
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = (640, 360)
    scene.render.filepath = str(RENDER_DIR / "muzzle-closeup.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered", scene.render.filepath)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    objects = build_model()
    print("Built", ", ".join(obj.name for obj in objects))
    unapplied = [obj.name for obj in bpy.data.objects if obj.modifiers]
    if unapplied:
        raise RuntimeError("Unapplied modifiers: " + ", ".join(unapplied))
    # Only the grip keeps UVs. Primitive UVs vary slightly between runs.
    body = objects[0]
    for mesh in bpy.data.meshes:
        if mesh != body.data:
            while mesh.uv_layers:
                mesh.uv_layers.remove(mesh.uv_layers[0])
    bpy.ops.export_scene.gltf(
        filepath=str(GLB_PATH),
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_extras=True,
        export_animations=False,
        export_cameras=False,
        export_lights=False,
        use_visible=False,
        use_renderable=False,
    )
    print("Exported", GLB_PATH)
    render_views()


if __name__ == "__main__":
    main()
