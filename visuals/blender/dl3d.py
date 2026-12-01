"""DepthLoop 3D kit for Blender 4.2: materials, primitives, vehicles and an underwater set.

Every vehicle here is an original design in real metres. None is a copy of a product.
Body axes: X forward, Y to the side, Z up. Roll is a rotation about X.
"""
import math
import os
import random

import bpy
from mathutils import Vector

FONT_PATH = os.path.expanduser("~/.local/share/fonts/inter/InterDisplay-Bold.ttf")
NAVY, BLUE, CYAN, AMBER = "#0B1F33", "#0369A1", "#22D3EE", "#F59E0B"


def hexc(h):
    return tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


_mats = {}


def mat(name, color=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, emit=None, strength=0.0, transmission=0.0, bump=0.0, bump_scale=60.0, metres=False):
    if name in _mats and _mats[name].name in bpy.data.materials:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = transmission
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    if bump:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 6
        if metres:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = bump
        nt.links.new(noise.outputs["Fac"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    _mats[name] = m
    return m


def M(key):
    table = dict(
        frame=lambda: mat("frame", (0.015, 0.015, 0.017), 0.6, bump=0.08, bump_scale=220),
        shell=lambda: mat("shell", hexc(BLUE), 0.3, bump=0.01, bump_scale=500),
        yellow=lambda: mat("yellow", hexc("#F2B10C"), 0.33, bump=0.008, bump_scale=600),
        synfoam=lambda: mat("synfoam", hexc("#F2B10C"), 0.55, bump=0.05, bump_scale=900),
        hull=lambda: mat("hull", (0.05, 0.06, 0.07), 0.6, bump=0.1, bump_scale=40),
        antifoul=lambda: mat("antifoul", hexc("#8E2A1E"), 0.75, bump=0.12, bump_scale=60),
        orange=lambda: mat("orange", hexc("#E8590C"), 0.45),
        green=lambda: mat("green_led", (0.2, 1.0, 0.4), 0.3, emit=(0.2, 1.0, 0.4), strength=6.0),
        foam=lambda: mat("foam", hexc("#F4F1E6"), 0.8, bump=0.25, bump_scale=120),
        alu=lambda: mat("alu", (0.62, 0.64, 0.67), 0.3, 1.0, bump=0.02, bump_scale=400),
        steel=lambda: mat("steel", (0.35, 0.36, 0.38), 0.4, 1.0),
        lead=lambda: mat("lead", (0.16, 0.17, 0.19), 0.5, 1.0),
        glass=lambda: mat("glass", (0.92, 0.97, 1.0), 0.02, transmission=1.0),
        prop=lambda: mat("prop", hexc(CYAN), 0.35),
        dark=lambda: mat("dark", (0.02, 0.02, 0.025), 0.35),
        rubber=lambda: mat("rubber", (0.03, 0.03, 0.03), 0.8),
        lamp=lambda: mat("lamp", (1, 1, 1), 0.2, emit=(1.0, 0.86, 0.66), strength=1.6),
        white=lambda: mat("white", (0.9, 0.9, 0.9), 0.4),
        cable=lambda: mat("cable_amber", hexc(AMBER), 0.5),
        navy=lambda: mat("navy", hexc("#10314F"), 0.4),
    )
    return table[key]()


def _finish(obj, material, parent, bevel=0.0, smooth=True):
    obj.data.materials.append(material)
    if bevel:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bevel, 3
    if smooth:
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
        obj.select_set(False)
    if parent is not None:
        obj.parent = parent
    return obj


def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location, e.rotation_euler, e.parent = loc, rot, parent
    return e


def box(parent, size, loc, material, bevel=0.004, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return _finish(o, material, parent, bevel)


def cyl(parent, radius, depth, loc, material, rot=(0, 0, 0), open_ends=False, wall=0.0, verts=48, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc, rotation=rot, vertices=verts,
                                            end_fill_type="NOTHING" if open_ends else "NGON")
    else:
        bpy.ops.mesh.primitive_cone_add(radius1=radius, radius2=r2, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    if wall:
        s = o.modifiers.new("solid", "SOLIDIFY")
        s.thickness = wall
    return _finish(o, material, parent)


def sphere(parent, radius, loc, material, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc, segments=64, ring_count=32)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    o = _finish(o, material, parent, smooth=False)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.shade_smooth()
    o.select_set(False)
    return o


def torus(parent, major, minor, loc, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=loc, rotation=rot, major_segments=48, minor_segments=12)
    return _finish(bpy.context.object, material, parent)


def cable(parent, points, material, radius=0.004):
    cu = bpy.data.curves.new("cable", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("NURBS")
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(points))
    cu.bevel_depth, cu.bevel_resolution = radius, 4
    o = bpy.data.objects.new("cable", cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material)
    o.parent = parent
    return o


def label(parent, text, size, loc, rot, material, extrude=0.0015):
    cu = bpy.data.curves.new("text", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = text, size, extrude, "CENTER", "CENTER"
    if os.path.exists(FONT_PATH):
        cu.font = bpy.data.fonts.load(FONT_PATH)
    o = bpy.data.objects.new("label", cu)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, rot, parent
    o.data.materials.append(material)
    return o


def thruster(parent, loc, rot, r=0.048):
    """Ducted thruster; its axis is the local Z of the returned empty."""
    e = empty("thruster", parent, loc, rot)
    cyl(e, r, r * 1.2, (0, 0, 0), M("frame"), open_ends=True, wall=r * 0.13)
    for z in (-r * 0.6, r * 0.6):
        torus(e, r * 1.03, r * 0.1, (0, 0, z), M("frame"))
    cyl(e, r * 0.36, r * 1.5, (0, 0, 0), M("dark"))
    sphere(e, r * 0.36, (0, 0, r * 0.75), M("dark"), scale=(1, 1, 0.8))
    for i in range(3):
        a = i * 2 * math.pi / 3
        box(e, (r * 0.7, r * 0.34, r * 0.06), (r * 0.56 * math.cos(a), r * 0.56 * math.sin(a), r * 0.15), M("prop"), 0.001, rot=(math.radians(30), 0, a))
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        box(e, (r * 0.62, r * 0.07, r * 0.2), (r * 0.66 * math.cos(a), r * 0.66 * math.sin(a), -r * 0.4), M("frame"), 0, rot=(0, 0, a))
    return e


def hover_vehicle(bar=False, foam=False, lead=False):
    """The school's eight-thruster hover vehicle: 0.50 m wide, 0.24 m tall. Returns the root empty."""
    root = empty("hover8")
    for y in (-0.19, 0.19):
        box(root, (0.46, 0.012, 0.215), (0, y, -0.005), M("frame"), 0.004)
        for x in (-0.2, 0.2):
            for z in (-0.09, 0.08):
                cyl(root, 0.006, 0.018, (x, y, z), M("steel"), rot=(math.pi / 2, 0, 0), verts=12)
        box(root, (0.30, 0.016, 0.014), (0, y * 1.03, -0.112), M("rubber"), 0.004)       # skid
    for x in (-0.17, 0.17):
        box(root, (0.028, 0.39, 0.018), (x, 0, -0.105), M("frame"), 0.003)
        box(root, (0.028, 0.39, 0.018), (x, 0, 0.045), M("frame"), 0.003)
    # buoyancy float with a recessed top panel and the wordmark
    box(root, (0.44, 0.365, 0.062), (0, 0, 0.088), M("shell"), 0.022)
    box(root, (0.30, 0.22, 0.004), (0, 0, 0.1195), M("navy"), 0.002)
    label(root, "depthloop", 0.034, (0.2215, 0, 0.088), (math.pi / 2, 0, math.pi / 2), M("white"))
    for x in (-0.15, 0.15):                                                             # grab handles
        torus(root, 0.03, 0.005, (x, 0, 0.121), M("steel"), rot=(math.pi / 2, 0, 0))
    # electronics tube, flanges, clear dome and camera
    cyl(root, 0.055, 0.29, (-0.02, 0, -0.012), M("glass"), rot=(0, math.pi / 2, 0))
    cyl(root, 0.047, 0.26, (-0.02, 0, -0.012), M("dark"), rot=(0, math.pi / 2, 0))
    for x in (-0.165, 0.125):
        cyl(root, 0.061, 0.014, (x, 0, -0.012), M("alu"), rot=(0, math.pi / 2, 0))
    sphere(root, 0.055, (0.132, 0, -0.012), M("glass"))
    cyl(root, 0.022, 0.04, (0.14, 0, -0.012), M("dark"), rot=(0, math.pi / 2, 0))
    cyl(root, 0.014, 0.006, (0.162, 0, -0.012), M("glass"), rot=(0, math.pi / 2, 0), verts=24)
    # battery tube underneath
    cyl(root, 0.04, 0.27, (0, 0, -0.085), M("alu"), rot=(0, math.pi / 2, 0))
    for x in (-0.138, 0.138):
        cyl(root, 0.044, 0.012, (x, 0, -0.085), M("frame"), rot=(0, math.pi / 2, 0))
    # two small lamps beside the dome
    for y in (-0.105, 0.105):
        cyl(root, 0.02, 0.05, (0.165, y, 0.0), M("alu"), rot=(0, math.pi / 2, 0), verts=24)
        cyl(root, 0.017, 0.004, (0.191, y, 0.0), M("lamp"), rot=(0, math.pi / 2, 0), verts=24)
    # eight thrusters with their cables
    for x in (-0.12, 0.12):
        for y in (-0.238, 0.238):
            thruster(root, (x, y, 0.0), (0, 0, 0))
            box(root, (0.022, 0.05, 0.014), (x, y * 0.9, 0.0), M("frame"), 0.002)
            cable(root, [(x, y * 0.82, 0.01), (x * 0.9, y * 0.6, 0.035), (x * 0.5, y * 0.3, 0.03), (-0.15, y * 0.1, -0.012)], M("rubber"), 0.0035)
    for x, y, yaw in ((0.165, 0.115, -45), (0.165, -0.115, 45), (-0.165, 0.115, 45), (-0.165, -0.115, -45)):
        thruster(root, (x, y, -0.05), (math.pi / 2, 0, math.radians(yaw) + math.pi / 2), r=0.044)
        cable(root, [(x, y, -0.03), (x * 0.8, y * 0.7, 0.0), (-0.16, y * 0.3, -0.012)], M("rubber"), 0.0035)
    parts = {}
    if bar:
        parts["bar"] = light_bar(root)
    if foam:
        parts["foam"] = box(root, (0.20, 0.27, 0.062), (-0.07, 0, 0.153), M("foam"), 0.012)
    if lead:
        parts["lead"] = box(root, (0.10, 0.09, 0.03), (0, 0, -0.14), M("lead"), 0.004)
    root["parts"] = list(parts.keys())
    return root, parts


def light_bar(root, z=0.205):
    e = empty("lightbar", root)
    box(e, (0.045, 0.37, 0.038), (0.06, 0, z), M("alu"), 0.008)
    for y in (-0.15, 0.15):
        box(e, (0.014, 0.014, 0.08), (0.06, y, z - 0.052), M("frame"), 0.002)
        box(e, (0.03, 0.03, 0.006), (0.06, y, 0.122), M("steel"), 0.001)
    for y in (-0.13, -0.045, 0.045, 0.13):
        cyl(e, 0.0155, 0.005, (0.0835, y, z), M("lamp"), rot=(0, math.pi / 2, 0), verts=24)
        torus(e, 0.0165, 0.0025, (0.0845, y, z), M("frame"), rot=(0, math.pi / 2, 0))
    cable(e, [(0.04, 0.17, z), (0.0, 0.185, 0.16), (-0.05, 0.17, 0.11), (-0.1, 0.1, 0.05)], M("rubber"), 0.004)
    return e


def torpedo_auv():
    """Survey AUV: 1.6 m long, 0.19 m in diameter, with fins, propeller and a mast."""
    root = empty("torpedo")
    r = 0.095
    cyl(root, r, 1.1, (0, 0, 0), M("yellow"), rot=(0, math.pi / 2, 0), verts=64)
    sphere(root, r, (0.55, 0, 0), M("navy"), scale=(2.4, 1, 1))
    cyl(root, r, 0.34, (-0.72, 0, 0), M("yellow"), rot=(0, -math.pi / 2, 0), r2=0.03, verts=64)
    for x in (0.25, -0.2):
        cyl(root, r * 1.004, 0.012, (x, 0, 0), M("frame"), rot=(0, math.pi / 2, 0), verts=64)
    box(root, (0.34, 0.012, 0.06), (0.0, r * 0.99, -0.01), M("dark"), 0.003)             # sonar panels
    box(root, (0.34, 0.012, 0.06), (0.0, -r * 0.99, -0.01), M("dark"), 0.003)
    for a in (0, 90, 180, 270):                                                          # cruciform fins
        fin = empty("fin", root, (-0.74, 0, 0), (math.radians(a), 0, 0))
        box(fin, (0.11, 0.008, 0.12), (0, 0, 0.085), M("navy"), 0.003)
    cyl(root, 0.022, 0.05, (-0.905, 0, 0), M("dark"), rot=(0, math.pi / 2, 0))
    for i in range(3):
        a = i * 2 * math.pi / 3
        blade = empty("blade", root, (-0.915, 0, 0), (a, 0, 0))
        box(blade, (0.006, 0.03, 0.07), (0, 0, 0.045), M("prop"), 0.001, rot=(0, 0, math.radians(30)))
    cyl(root, 0.008, 0.16, (-0.35, 0, r + 0.07), M("dark"))                             # antenna mast
    sphere(root, 0.014, (-0.35, 0, r + 0.155), M("lamp"))
    label(root, "depthloop", 0.05, (0.0, -r * 0.72, r * 0.69), (math.radians(46), 0, 0), M("navy"), extrude=0.001)
    return root


def glider():
    """Underwater glider: 1.8 m body, 1.0 m wing span, no propeller."""
    root = empty("glider")
    r = 0.11
    cyl(root, r, 1.2, (0, 0, 0), M("yellow"), rot=(0, math.pi / 2, 0), verts=64)
    sphere(root, r, (0.6, 0, 0), M("yellow"), scale=(2.6, 1, 1))
    cyl(root, r, 0.45, (-0.82, 0, 0), M("yellow"), rot=(0, -math.pi / 2, 0), r2=0.025, verts=64)
    for side in (-1, 1):
        wing = empty("wing", root, (-0.05, side * r * 0.9, 0), (0, 0, side * math.radians(28)))
        box(wing, (0.16, 0.5, 0.008), (0, side * 0.25, 0), M("navy"), 0.003)
    box(root, (0.16, 0.008, 0.2), (-0.95, 0, 0.09), M("navy"), 0.003)                    # tail fin
    cyl(root, 0.006, 0.45, (-1.0, 0, 0.3), M("dark"), rot=(0, math.radians(-25), 0))    # antenna
    cyl(root, r * 1.004, 0.012, (0.2, 0, 0), M("frame"), rot=(0, math.pi / 2, 0), verts=64)
    sphere(root, 0.03, (0.3, 0, -r * 0.9), M("dark"))                                    # sensor
    return root


def work_rov():
    """Work-class ROV: 2.4 m long, 1.5 m wide, 1.6 m tall, foam block on top, two arms."""
    root = empty("work_rov")
    L, W, H = 2.4, 1.5, 1.6
    box(root, (L, W, 0.5), (0, 0, H / 2 - 0.25), M("synfoam"), 0.06)                     # buoyancy block
    label(root, "depthloop", 0.2, (0, -W / 2 - 0.004, H / 2 - 0.25), (math.pi / 2, 0, 0), M("navy"), extrude=0.004)
    t = 0.07
    for x in (-L / 2 + t, L / 2 - t):
        for y in (-W / 2 + t, W / 2 - t):
            box(root, (t, t, H - 0.5), (x, y, -0.25), M("alu"), 0.01)
    for z in (-H / 2 + t / 2, -0.05):
        for y in (-W / 2 + t, W / 2 - t):
            box(root, (L - t, t, t), (0, y, z), M("alu"), 0.01)
        for x in (-L / 2 + t, 0, L / 2 - t):
            box(root, (t, W - t, t), (x, 0, z), M("alu"), 0.01)
    box(root, (1.0, 0.7, 0.45), (-0.3, 0, -0.3), M("frame"), 0.03)                       # hydraulic and electronics pods
    cyl(root, 0.16, 0.9, (0.2, 0.35, -0.35), M("alu"), rot=(0, math.pi / 2, 0))
    cyl(root, 0.16, 0.9, (0.2, -0.35, -0.35), M("alu"), rot=(0, math.pi / 2, 0))
    for x in (-0.8, 0.8):
        for y in (-0.5, 0.5):
            thruster(root, (x, y, 0.35), (0, 0, 0), r=0.17)
    for x, y, yaw in ((0.95, 0.55, -45), (0.95, -0.55, 45), (-0.95, 0.55, 45), (-0.95, -0.55, -45)):
        thruster(root, (x, y, -0.55), (math.pi / 2, 0, math.radians(yaw) + math.pi / 2), r=0.17)
    for y in (-0.4, 0.4):                                                                # manipulator arms
        sh = empty("arm", root, (L / 2 - 0.05, y, -0.45), (0, math.radians(20), math.radians(-12 if y > 0 else 12)))
        cyl(sh, 0.06, 0.55, (0.27, 0, 0), M("steel"), rot=(0, math.pi / 2, 0))
        sphere(sh, 0.08, (0.55, 0, 0), M("dark"))
        fore = empty("fore", sh, (0.55, 0, 0), (0, math.radians(-55), 0))
        cyl(fore, 0.05, 0.5, (0.25, 0, 0), M("steel"), rot=(0, math.pi / 2, 0))
        for dz in (-0.035, 0.035):
            box(fore, (0.16, 0.03, 0.02), (0.58, 0, dz), M("dark"), 0.004)
    for y in (-0.55, 0, 0.55):                                                           # lights and camera
        cyl(root, 0.07, 0.12, (L / 2 - 0.02, y, 0.05), M("alu"), rot=(0, math.pi / 2, 0), verts=24)
        cyl(root, 0.06, 0.01, (L / 2 + 0.045, y, 0.05), M("lamp" if y else "glass"), rot=(0, math.pi / 2, 0), verts=24)
    return root


def tether(points, radius=0.012):
    return cable(None, points, M("cable"), radius)


# ---------------------------------------------------------------- the water

def underwater(scene, seabed_z=-2.6, haze_start=1.5, haze_depth=14.0, seed=4, specks=600, speck_box=((-3, -3, -1.6), (2.5, 3, 1.8))):
    """Blue gradient water, sunlight with moving caustics, soft light shafts, a sandy seabed, drifting specks."""
    world = bpy.data.worlds.new("sea")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    mp = nt.nodes.new("ShaderNodeMapRange")
    mp.inputs["From Min"].default_value, mp.inputs["From Max"].default_value = -0.35, 0.9
    ramp.color_ramp.elements[0].color = (0.002, 0.016, 0.04, 1)
    ramp.color_ramp.elements[1].color = (0.03, 0.30, 0.48, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mp.inputs["Value"])
    nt.links.new(mp.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    world.mist_settings.start, world.mist_settings.depth, world.mist_settings.falloff = haze_start, haze_depth, "QUADRATIC"

    # sunlight with a rippling caustic pattern (a spot light high above, textured)
    sun = bpy.data.objects.new("sunspot", bpy.data.lights.new("sunspot", "SPOT"))
    sun.location, sun.data.spot_size, sun.data.spot_blend = (1.5, -1.0, 14.0), math.radians(70), 0.6
    sun.data.energy, sun.data.color, sun.data.shadow_soft_size = 11000.0, (0.75, 0.93, 1.0), 0.15
    sun.rotation_euler = (Vector((0, 0, -1)) - sun.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(sun)
    sun.data.use_nodes = True
    ln = sun.data.node_tree
    em = ln.nodes["Emission"]
    ltc = ln.nodes.new("ShaderNodeTexCoord")
    lmap = ln.nodes.new("ShaderNodeMapping")
    lmap.name = "caustic_map"
    lmap.inputs["Scale"].default_value = (26, 26, 26)
    vor = ln.nodes.new("ShaderNodeTexVoronoi")
    vor.feature, vor.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 1.0
    cr = ln.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.0, (1, 1, 1, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.22, (0.16, 0.16, 0.16, 1)
    gain = ln.nodes.new("ShaderNodeMath")
    gain.operation = "MULTIPLY"
    gain.inputs[1].default_value = 3.2
    ln.links.new(ltc.outputs["Normal"], lmap.inputs["Vector"])
    ln.links.new(lmap.outputs["Vector"], vor.inputs["Vector"])
    ln.links.new(vor.outputs["Distance"], cr.inputs["Fac"])
    ln.links.new(cr.outputs["Color"], gain.inputs[0])
    ln.links.new(gain.outputs["Value"], em.inputs["Strength"])
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "AREA"))
    fill.data.energy, fill.data.size, fill.data.color = 40.0, 3.0, (0.5, 0.8, 1.0)
    fill.location = (2.5, -2.0, 0.2)
    fill.rotation_euler = (Vector((0, 0, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(fill)

    # seabed: displaced sand with a few rocks
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=160, size=70, location=(0, 0, seabed_z))
    bed = bpy.context.object
    tex = bpy.data.textures.new("dunes", "CLOUDS")
    tex.noise_scale = 3.0
    d = bed.modifiers.new("dunes", "DISPLACE")
    d.texture, d.strength = tex, 0.5
    bpy.ops.object.shade_smooth()
    bed.data.materials.append(mat("sand", (0.24, 0.205, 0.15), 0.95, bump=0.6, bump_scale=18))
    env = empty("seabed_set")
    bed.parent = env
    rnd = random.Random(seed)
    rtex = bpy.data.textures.new("rock", "CLOUDS")
    rtex.noise_scale = 0.6
    for _ in range(26):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=rnd.uniform(0.12, 0.5), subdivisions=3,
                                              location=(rnd.uniform(-14, 3), rnd.uniform(-9, 9), seabed_z + 0.05))
        rock = bpy.context.object
        rock.scale = (rnd.uniform(0.8, 1.6), rnd.uniform(0.8, 1.4), rnd.uniform(0.4, 0.8))
        rd = rock.modifiers.new("rough", "DISPLACE")
        rd.texture, rd.strength = rtex, 0.25
        bpy.ops.object.shade_smooth()
        rock.data.materials.append(mat("rock", (0.11, 0.115, 0.11), 0.9, bump=0.5, bump_scale=30))
        rock.parent = env

    # soft shafts of light: long transparent glowing cones behind the subject
    sm = bpy.data.materials.new("shaft")
    sm.use_nodes = True
    st = sm.node_tree
    st.nodes.remove(st.nodes["Principled BSDF"])
    tr, emn, mix = st.nodes.new("ShaderNodeBsdfTransparent"), st.nodes.new("ShaderNodeEmission"), st.nodes.new("ShaderNodeMixShader")
    lw = st.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    inv = st.nodes.new("ShaderNodeMath")
    inv.operation = "MULTIPLY"
    inv.inputs[1].default_value = 0.045
    sub = st.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    sub.inputs[0].default_value = 1.0
    emn.inputs["Color"].default_value, emn.inputs["Strength"].default_value = (0.45, 0.85, 1.0, 1), 1.0
    st.links.new(lw.outputs["Facing"], sub.inputs[1])
    st.links.new(sub.outputs["Value"], inv.inputs[0])
    st.links.new(inv.outputs["Value"], mix.inputs["Fac"])
    st.links.new(tr.outputs["BSDF"], mix.inputs[1])
    st.links.new(emn.outputs["Emission"], mix.inputs[2])
    st.links.new(mix.outputs["Shader"], st.nodes["Material Output"].inputs["Surface"])
    for _ in range(14):
        x, y = rnd.uniform(-10, -3), rnd.uniform(-6, 6)
        bpy.ops.mesh.primitive_cone_add(radius1=rnd.uniform(0.35, 0.8), radius2=0.05, depth=16, vertices=24,
                                        location=(x, y, seabed_z + 8), rotation=(math.radians(rnd.uniform(-10, -4)), math.radians(rnd.uniform(4, 10)), 0))
        shaft = bpy.context.object
        shaft.data.materials.append(sm)
        shaft.visible_shadow = False

    # drifting specks ("marine snow")
    bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=1)
    mesh = bpy.context.object.data
    bpy.data.objects.remove(bpy.context.object)
    mesh.materials.append(mat("speck", (0.8, 0.9, 1.0), 0.6, emit=(0.7, 0.9, 1.0), strength=0.5))
    lo, hi = speck_box
    holder = empty("specks", env)
    for _ in range(specks):
        o = bpy.data.objects.new("speck", mesh)
        o.location = tuple(rnd.uniform(a, b) for a, b in zip(lo, hi))
        o.scale = (rnd.uniform(0.0012, 0.0045),) * 3
        o.parent = holder
        scene.collection.objects.link(o)
    return dict(sun=sun, caustic_map=lmap, specks=holder, env=env)


def camera(scene, loc, target, lens=50, fstop=4.0):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = loc
    look(cam, target)
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = (Vector(target) - Vector(loc)).length
    cam.data.dof.aperture_fstop = fstop
    return cam


def look(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def render_setup(scene, width=1920, samples=64, haze_color=(0.012, 0.11, 0.19)):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = width, width * 9 // 16, 100
    scene.render.fps = 30
    try:
        scene.view_settings.view_transform = "Filmic"
        scene.view_settings.look = "Medium High Contrast"
    except TypeError:
        pass
    # distance haze: mix the picture towards the water colour using the mist pass
    bpy.context.view_layer.use_pass_mist = True
    scene.use_nodes = True
    nt = scene.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    rl, mix, out = nt.nodes.new("CompositorNodeRLayers"), nt.nodes.new("CompositorNodeMixRGB"), nt.nodes.new("CompositorNodeComposite")
    mix.inputs[2].default_value = (*haze_color, 1)
    damp = nt.nodes.new("CompositorNodeMath")
    damp.operation = "MULTIPLY"
    damp.inputs[1].default_value = 0.82                      # keep a little of the water gradient at the far distance
    nt.links.new(rl.outputs["Mist"], damp.inputs[0])
    nt.links.new(damp.outputs["Value"], mix.inputs[0])
    nt.links.new(rl.outputs["Image"], mix.inputs[1])
    nt.links.new(mix.outputs["Image"], out.inputs["Image"])


# ---------------------------------------------------------------- additions (21 Nov): more detail and new pieces

def work_rov_details(root, L=2.4, W=1.5, H=1.6):
    """Extra parts for the work-class ROV: lift point, tether termination, sonar, pan-tilt camera, skids."""
    box(root, (0.5, 0.14, 0.06), (0, 0, H / 2 + 0.03), M("steel"), 0.01)                # lift bar
    torus(root, 0.09, 0.025, (0, 0, H / 2 + 0.14), M("steel"), rot=(math.pi / 2, 0, 0))   # lift eye
    cyl(root, 0.07, 0.22, (-0.5, 0, H / 2 + 0.11), M("dark"))                            # tether termination
    cyl(root, 0.09, 0.05, (-0.5, 0, H / 2 + 0.02), M("steel"))
    cyl(root, 0.06, 0.18, (0.8, 0, H / 2 + 0.09), M("dark"))                             # obstacle sonar
    sphere(root, 0.07, (0.8, 0, H / 2 + 0.2), M("orange"), scale=(1, 1, 0.7))
    pt = empty("pan_tilt", root, (L / 2 - 0.1, -0.45, -0.35))                             # pan-tilt camera
    box(pt, (0.12, 0.16, 0.14), (0, 0, 0), M("dark"), 0.02)
    cyl(pt, 0.05, 0.08, (0.09, 0, 0), M("alu"), rot=(0, math.pi / 2, 0))
    cyl(pt, 0.04, 0.01, (0.135, 0, 0), M("glass"), rot=(0, math.pi / 2, 0))
    for y in (-W / 2 + 0.05, W / 2 - 0.05):                                              # skids
        box(root, (L - 0.2, 0.08, 0.08), (0, y, -H / 2 - 0.02), M("dark"), 0.02)
    for x in (-0.6, 0.6):                                                                # orange marker strips
        box(root, (0.12, W + 0.004, 0.04), (x, 0, H / 2 - 0.05), M("orange"), 0.005)


def hull_mesh(name, length=24.0, beam=7.0, depth=2.6, n_x=60, n_s=20):
    """A simple ship hull below the waterline, built from cross-sections. Waterline at z = 0, bow towards +x."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for i in range(n_x + 1):
        u = i / n_x                                          # 0 stern, 1 bow
        x = (u - 0.5) * length
        half = beam / 2 * (1 - (2 * u - 1) ** 8) ** 0.5 if u > 0.5 else beam / 2 * (0.82 + 0.18 * (u / 0.5) ** 0.5)
        dz = depth * (1 - (max(0.0, u - 0.6) / 0.4) ** 2.2) * (0.75 + 0.25 * min(1.0, u / 0.15))
        ring = []
        for j in range(n_s + 1):
            a = math.pi * j / n_s                            # 0 port waterline, pi starboard waterline
            y = -half * math.cos(a)
            z = -dz * math.sin(a) ** 0.55
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for i in range(n_x):
        for j in range(n_s):
            bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][j + 1], rings[i][j + 1]))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    return o


def ship(z_waterline=6.0):
    """Support vessel seen from below: dark hull with red antifouling, keel, propeller, rudder, A-frame cable sheave."""
    root = empty("ship", None, (0, 0, z_waterline))
    h = hull_mesh("hull")
    h.data.materials.append(M("antifoul"))
    h.parent = root
    box(root, (20.0, 0.25, 0.35), (-0.5, 0, -2.75), M("hull"), 0.05)                     # keel
    cyl(root, 0.18, 1.6, (-11.8, 0, -1.6), M("steel"), rot=(0, math.pi / 2, 0))          # shaft
    for i in range(4):                                                                   # propeller
        bl = empty("blade", root, (-12.6, 0, -1.6), (i * math.pi / 2 + 0.3, 0, 0))
        box(bl, (0.12, 0.5, 0.9), (0, 0, 0.5), M("alu"), 0.02, rot=(0, 0, math.radians(25)))
    box(root, (1.4, 0.18, 2.0), (-13.4, 0, -1.4), M("hull"), 0.05)                       # rudder
    for x in (-6, 0, 6):                                                                  # hull anodes
        box(root, (0.5, 0.1, 0.2), (x, 3.2, -1.2), M("alu"), 0.02, rot=(0.5, 0, 0))
    return root


def sea_surface(z=6.0, size=1500.0):
    """The underside of the sea surface: a bright, rippling sheet seen from below."""
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    o = bpy.context.object
    m = bpy.data.materials.new("surface_under")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.45                    # per metre: ripples a couple of metres across
    noise.inputs["Detail"].default_value = 2.5
    noise.inputs["Distortion"].default_value = 0.8
    stc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(stc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.30, (0.10, 0.38, 0.55, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.80, (0.62, 0.88, 0.98, 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    win = nt.nodes.new("ShaderNodeMapRange")
    win.inputs["From Min"].default_value, win.inputs["From Max"].default_value = 0.25, 0.98
    win.inputs["To Min"].default_value, win.inputs["To Max"].default_value = 0.85, 0.0
    nt.links.new(lw.outputs["Facing"], win.inputs["Value"])
    nt.links.new(win.outputs["Result"], em.inputs["Strength"])
    nt.links.new(em.outputs["Emission"], nt.nodes["Material Output"].inputs["Surface"])
    o.data.materials.append(m)
    o.visible_shadow = False
    return o, noise


def docking_station(seabed_z=-2.6):
    """Seabed garage for a resident hovering vehicle. Opening faces +x. Returns the root empty."""
    root = empty("dock", None, (0, 0, seabed_z))
    Lg, Wg, Hg, t = 1.1, 0.9, 0.5, 0.045
    z0 = 0.12                                                                            # floor height above the seabed
    for x in (-Lg / 2, Lg / 2):                                                          # corner posts
        for y in (-Wg / 2, Wg / 2):
            box(root, (t, t, Hg + z0), (x, y, (Hg + z0) / 2), M("yellow"), 0.008)
    for z in (z0, Hg + z0):                                                              # top and bottom rails
        for y in (-Wg / 2, Wg / 2):
            box(root, (Lg + t, t, t), (0, y, z), M("yellow"), 0.008)
        box(root, (t, Wg + t, t), (-Lg / 2, 0, z), M("yellow"), 0.008)
        box(root, (t, Wg + t, t), (Lg / 2, 0, z), M("yellow"), 0.008) if z > z0 else None
    box(root, (Lg, Wg, 0.03), (0, 0, z0), M("dark"), 0.006)                              # floor
    box(root, (Lg + 0.06, Wg + 0.06, 0.03), (0, 0, Hg + z0 + 0.03), M("navy"), 0.01)      # roof
    for y in (-Wg / 2, Wg / 2):                                                          # side walls, lower half open
        box(root, (Lg * 0.92, 0.01, Hg * 0.55), (0, y, z0 + Hg * 0.68), M("navy"), 0.004)
    box(root, (0.01, Wg * 0.92, Hg * 0.9), (-Lg / 2, 0, z0 + Hg / 2), M("navy"), 0.004)   # back wall
    label(root, "depthloop", 0.08, (0, -Wg / 2 - 0.01, z0 + Hg * 0.68), (math.pi / 2, 0, 0), M("white"), extrude=0.002)
    for y in (-Wg / 2, Wg / 2):                                                          # funnel guides at the opening
        g = empty("guide", root, (Lg / 2, y, z0 + Hg / 2), (0, 0, math.radians(35) * (1 if y > 0 else -1)))
        box(g, (0.35, 0.02, Hg * 0.8), (0.175, 0, 0), M("yellow"), 0.006)
    box(root, (0.36, 0.28, 0.03), (-0.05, 0, z0 + 0.03), M("steel"), 0.006)              # inductive charging pad
    cyl(root, 0.09, 0.01, (-0.05, 0, z0 + 0.05), M("navy"))
    for y in (-0.25, 0.25):                                                              # status lights on the roof front
        sphere(root, 0.025, (Lg / 2 + 0.01, y, Hg + z0 + 0.06), M("green"))
    for y in (-Wg / 2 - 0.12, Wg / 2 + 0.12):                                            # mud mats along the sides
        box(root, (Lg + 0.3, 0.22, 0.035), (0, y, 0.018), M("yellow"), 0.006)
    for x in (-Lg / 2, Lg / 2):                                                          # legs to the mud mats
        for y in (-Wg / 2, Wg / 2):
            box(root, (0.03, 0.2, 0.03), (x, y * 1.12, 0.06), M("yellow"), 0.004)
    cable(root, [(-Lg / 2, 0.2, z0), (-Lg / 2 - 0.7, 0.4, 0.04), (-Lg / 2 - 2.5, 0.1, 0.05), (-Lg / 2 - 7, -0.8, 0.05)], M("cable"), 0.025)
    return root


# ---------------------------------------------------------------- additions (22 Nov): structures for episode 1.1

def wellhead(seabed_z=-2.6):
    """Subsea wellhead with a valve tree: guide base, tall valve block, ROV handle panel, guide posts. About 3 m tall."""
    root = empty("wellhead", None, (0, 0, seabed_z))
    box(root, (3.2, 3.2, 0.25), (0, 0, 0.12), M("yellow"), 0.04)                          # guide base
    for x in (-1.4, 1.4):
        for y in (-1.4, 1.4):
            cyl(root, 0.09, 2.6, (x, y, 1.4), M("yellow"), verts=24)                      # guide posts
            cyl(root, 0.12, 0.25, (x, y, 2.7), M("yellow"), r2=0.06, verts=24)
    cyl(root, 0.45, 0.9, (0, 0, 0.7), M("steel"))                                         # wellhead housing
    box(root, (1.3, 1.1, 1.5), (0, 0, 1.85), M("orange"), 0.06)                            # valve block
    cyl(root, 0.32, 0.6, (0, 0, 2.9), M("steel"))                                          # tree cap
    cyl(root, 0.36, 0.08, (0, 0, 3.22), M("orange"))
    for z in (1.5, 2.15):                                                                  # flow line and side valves
        cyl(root, 0.14, 1.4, (1.1, 0, z), M("steel"), rot=(0, math.pi / 2, 0))
        cyl(root, 0.2, 0.18, (1.85, 0, z), M("dark"), rot=(0, math.pi / 2, 0))
    panel = empty("rov_panel", root, (0, -0.56, 1.85))                                     # ROV operating panel
    box(panel, (1.0, 0.06, 0.9), (0, -0.03, 0), M("navy"), 0.01)
    for i, x in enumerate((-0.3, 0.0, 0.3)):
        cyl(panel, 0.07, 0.12, (x, -0.1, 0.15), M("steel"), rot=(math.pi / 2, 0, 0))
        handle = box(panel, (0.22, 0.04, 0.04), (x, -0.17, 0.15), M("dark"), 0.01, rot=(0, math.radians(30 * i), 0))
        handle.name = f"valve_handle_{i}"
    label(panel, "V1  V2  V3", 0.07, (0, -0.07, -0.22), (math.pi / 2, 0, 0), M("white"), extrude=0.002)
    return root


def pipeline(length=60.0, radius=0.32, seabed_z=-2.6, x0=-20.0, burial=0.12):
    """Concrete-coated pipeline lying on the seabed along x, with field joints and anodes."""
    root = empty("pipeline", None, (x0, 0, seabed_z + radius - burial))
    cyl(root, radius, length, (length / 2, 0, 0), mat("concrete", (0.22, 0.22, 0.2), 0.92, bump=0.35, bump_scale=6, metres=True), rot=(0, math.pi / 2, 0), verts=64)
    for i in range(1, int(length / 12.2) + 1):
        x = i * 12.2
        cyl(root, radius * 0.93, 0.6, (x, 0, 0), mat("joint", (0.12, 0.13, 0.14), 0.6), rot=(0, math.pi / 2, 0), verts=64)
        if i % 2:
            cyl(root, radius * 1.03, 0.35, (x + 2.0, 0, 0), M("alu"), rot=(0, math.pi / 2, 0), verts=64)   # bracelet anode
    return root


def monopile(seabed_z=-2.6, radius=3.0, height=14.0, x=0.0, y=0.0):
    """Wind turbine foundation: a big steel tube rising out of rock scour protection, with two J-tube cables."""
    root = empty("monopile", None, (x, y, seabed_z))
    pm = mat("pile_growth", (0.10, 0.12, 0.09), 0.95, bump=0.6, bump_scale=3, metres=True)
    nt = pm.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    patches = nt.nodes.new("ShaderNodeTexNoise")
    patches.inputs["Scale"].default_value = 0.7
    patches.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], patches.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.45, (0.30, 0.29, 0.24, 1)   # bare weathered steel
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.55, (0.09, 0.12, 0.07, 1)   # weed and mussels
    nt.links.new(patches.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    cyl(root, radius, height, (0, 0, height / 2), pm, verts=128)
    for a in (0.6, 1.1):                                                                   # J-tubes with power cables
        cx, cy = math.cos(a) * (radius + 0.35), math.sin(a) * (radius + 0.35)
        cyl(root, 0.18, height, (cx, cy, height / 2), M("steel"), verts=32)
        cable(root, [(cx, cy, 0.4), (cx * 1.4, cy * 1.6, 0.15), (cx * 3, cy * 4, 0.1), (cx * 6, cy * 8, 0.1)], M("cable"), 0.08)
    rnd = random.Random(7)                                                                 # scour protection rock
    rtex = bpy.data.textures.new("scour", "CLOUDS")
    rtex.noise_scale = 0.4
    for _ in range(140):
        r = rnd.uniform(radius + 0.3, radius + 6)
        a = rnd.uniform(0, 2 * math.pi)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=rnd.uniform(0.15, 0.45), subdivisions=2,
                                              location=(x + r * math.cos(a), y + r * math.sin(a), seabed_z + 0.05))
        rock = bpy.context.object
        rock.scale = (1, rnd.uniform(0.7, 1.2), rnd.uniform(0.5, 0.8))
        d = rock.modifiers.new("rough", "DISPLACE")
        d.texture, d.strength = rtex, 0.15
        rock.data.materials.append(mat("rock", (0.11, 0.115, 0.11), 0.9, bump=0.5, bump_scale=30))
    return root


def net_pen(seabed_z=-2.6, radius=6.0, depth=5.5, top_z=4.0, cell=0.22):
    """Fish-farm net pen: a cylindrical mesh net hanging from the surface. The net is real geometry (wireframe)."""
    root = empty("net_pen", None, (0, 0, top_z))
    import bmesh
    n_a, n_z = int(2 * math.pi * radius / cell), int(depth / cell)
    me = bpy.data.meshes.new("net")
    bm = bmesh.new()
    rings = [[bm.verts.new((radius * math.cos(2 * math.pi * i / n_a), radius * math.sin(2 * math.pi * i / n_a), -depth * k / n_z))
              for i in range(n_a)] for k in range(n_z + 1)]
    for k in range(n_z):
        for i in range(n_a):
            j = (i + 1) % n_a
            bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    bm.to_mesh(me)
    bm.free()
    net = bpy.data.objects.new("net", me)
    bpy.context.scene.collection.objects.link(net)
    w = net.modifiers.new("net", "WIREFRAME")
    w.thickness, w.use_even_offset = 0.012, True
    net.data.materials.append(mat("netting", (0.06, 0.08, 0.07), 0.85))
    net.parent = root
    for z in (-depth * 0.5, -depth):                                                      # weight rope rings
        torus(root, radius, 0.04, (0, 0, z), M("dark"))
    for i in range(16):                                                                    # vertical ropes
        a = i * math.pi / 8
        cyl(root, 0.03, depth, (radius * math.cos(a), radius * math.sin(a), -depth / 2), M("dark"), verts=8)
    return root


def seabed_object(seabed_z=-2.6, loc=(0, 0)):
    """A rounded, encrusted object half sunk in the sand: the 'something on the seabed' a survey looks for."""
    root = empty("seabed_object", None, (loc[0], loc[1], seabed_z + 0.15))
    sphere(root, 0.45, (0, 0, 0), mat("encrusted", (0.16, 0.15, 0.12), 0.95, bump=0.9, bump_scale=25), scale=(1, 1, 0.8))
    cyl(root, 0.18, 0.12, (0, 0, 0.36), mat("encrusted", (0.16, 0.15, 0.12), 0.95, bump=0.9, bump_scale=25))
    cable(root, [(0.4, 0, -0.1), (0.9, 0.3, -0.12), (1.6, 0.2, -0.14)], mat("rusty", (0.25, 0.12, 0.06), 0.9), 0.02)
    return root


def scale_bar(loc, length=2.0, upright=True):
    """Survey scale pole: alternating 0.5 m black and white bands."""
    root = empty("scale_bar", None, loc)
    n = int(length / 0.5)
    for i in range(n):
        z = 0.25 + i * 0.5
        cyl(root, 0.04, 0.5, (0, 0, z) if upright else (z, 0, 0), M("white" if i % 2 else "dark"), rot=(0, 0, 0) if upright else (0, math.pi / 2, 0), verts=24)
    label(root, f"{length:g} m", 0.18, (0.25, 0, length + 0.15) if upright else (length / 2, 0, 0.25), (math.pi / 2, 0, 0), M("white"))
    return root
