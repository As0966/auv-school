"""Episode 1.1 animated shots 2, 4, 7, 9, 10, 11, 12, 14.

    ../blender/blender.sh -b -P anim_L1-01.py -- <shot> <frames> test 1 60 120   # test frames -> anim/<shot>/test_####.png
    ../blender/blender.sh -b -P anim_L1-01.py -- <shot> <frames> render            # all frames -> anim/<shot>/frames/####.png
"""
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "blender"))
import dl3d  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
SHOT, N, MODE = args[0], int(args[1]), args[2]
SAMPLES = 12
scene = dl3d.reset()
scene.frame_start, scene.frame_end = 1, N


def ease(s):
    s = min(max(s, 0.0), 1.0)
    return s * s * (3 - 2 * s)


def lerp(a, b, s):
    return tuple(x + (y - x) * s for x, y in zip(a, b))


def key_cam(cam, f, loc, target):
    cam.location = loc
    dl3d.look(cam, target)
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)


def drift_caustics(env, amount=0.8):
    cm = env["caustic_map"].inputs["Location"]
    for f, x in ((1, 0.0), (N, amount)):
        cm.default_value = (x, x * 0.6, 0)
        cm.keyframe_insert("default_value", frame=f)


def spin(objs, per_frame, axis=0):
    for f in range(1, N + 1):
        for i, o in enumerate(objs):
            r = list(o.get("_base", o.rotation_euler))
            if "_base" not in o:
                o["_base"] = list(o.rotation_euler)
            r = list(o["_base"])
            r[axis] += f * per_frame
            o.rotation_euler = r
            o.keyframe_insert("rotation_euler", frame=f)


def shot_2():
    """Camera sinks from just under the surface to the seabed, where the wellhead and the hover robot wait."""
    dl3d.sea_surface(8.0)
    dl3d.wellhead()
    h, _ = dl3d.hover_vehicle()
    h.location, h.rotation_euler = (1.4, -1.0, -1.2), (0, 0, math.radians(150))
    env = dl3d.underwater(scene, seabed_z=-2.6, haze_start=4, haze_depth=40, specks=2500, speck_box=((-10, -8, -2.5), (8, 8, 7.5)))
    cam = dl3d.camera(scene, (5.0, -5.5, 7.2), (0, 0, 9.0), lens=24, fstop=16)
    cam.data.dof.use_dof = False
    for f in range(1, N + 1, 3):
        s = ease((f - 1) / (N - 1))
        key_cam(cam, f, lerp((5.0, -5.5, 7.2), (4.2, -4.6, 0.3), s), lerp((-2, 3, 10.0), (0.2, 0.0, -1.3), s))
    key_cam(cam, N, (4.2, -4.6, 0.3), (0.2, 0.0, -1.3))
    drift_caustics(env)


def shot_4():
    """Slow half-orbit around the hover robot, which bobs gently."""
    h, _ = dl3d.hover_vehicle()
    env = dl3d.underwater(scene)
    cam = dl3d.camera(scene, (1.6, -0.9, 0.35), (0, 0, 0.03), lens=50, fstop=5.6)
    for f in range(1, N + 1, 2):
        a = math.radians(-30 + 70 * ease((f - 1) / (N - 1)))
        key_cam(cam, f, (1.85 * math.cos(a), 1.85 * math.sin(a), 0.35 + 0.1 * math.sin(f / 40)), (0, 0, 0.02))
        h.location = (0, 0, 0.015 * math.sin(f / 22))
        h.keyframe_insert("location", frame=f)
    drift_caustics(env)


def shot_7():
    """The work ROV is lowered on its tether past the camera towards the seabed."""
    r = dl3d.work_rov()
    dl3d.work_rov_details(r)
    t = dl3d.cyl(r, 0.035, 30.0, (-0.5, 0, 0.8 + 15.0), dl3d.M("cable"))
    env = dl3d.underwater(scene, seabed_z=-6.0, haze_start=3, haze_depth=30, specks=2500, speck_box=((-8, -8, -6), (6, 8, 8)))
    cam = dl3d.camera(scene, (5.2, -5.6, -2.6), (0, 0, 1.0), lens=30, fstop=11)
    for f in range(1, N + 1, 2):
        s = (f - 1) / (N - 1)
        z = 3.2 - 6.4 * ease(s)
        r.location, r.rotation_euler = (0, 0, z), (0, 0, math.radians(20 + 12 * s))
        r.keyframe_insert("location", frame=f)
        r.keyframe_insert("rotation_euler", frame=f)
        key_cam(cam, f, (5.2, -5.6, -2.6), (0, 0, z * 0.85))
    drift_caustics(env)


SIX = [("surge", 0, (0.35, 0, 0)), ("sway", 0, (0, 0.30, 0)), ("heave", 0, (0, 0, 0.22)),
       ("roll", 1, (25, 0, 0)), ("pitch", 1, (0, 20, 0)), ("yaw", 1, (0, 0, 70))]


def shot_9():
    """The hover robot moves in each of the six ways in turn: out and back."""
    h, _ = dl3d.hover_vehicle()
    env = dl3d.underwater(scene)
    cam = dl3d.camera(scene, (1.55, -1.1, 0.42), (0, 0, 0.03), lens=45, fstop=8)
    seg = N / 6
    for f in range(1, N + 1):
        i = min(int((f - 1) / seg), 5)
        s = ((f - 1) - i * seg) / seg
        w = math.sin(math.pi * ease(min(s / 0.9, 1.0)))         # out and back, then a short rest
        name, kind, v = SIX[i]
        if kind == 0:
            h.location, h.rotation_euler = tuple(c * w for c in v), (0, 0, 0)
        else:
            h.location, h.rotation_euler = (0, 0, 0), tuple(math.radians(c * w) for c in v)
        h.keyframe_insert("location", frame=f)
        h.keyframe_insert("rotation_euler", frame=f)
    drift_caustics(env)


def torpedo_with_prop():
    t = dl3d.torpedo_auv()
    blades = [o for o in t.children_recursive if o.name.startswith("blade")]
    return t, blades


def shot_10():
    """The torpedo pushes forward and turns gently: it steers only while it moves."""
    t, blades = torpedo_with_prop()
    env = dl3d.underwater(scene, seabed_z=-2.0, haze_start=3, haze_depth=28, specks=2500, speck_box=((-12, -8, -1.9), (14, 8, 4)))
    cam = dl3d.camera(scene, (0, -4.2, 0.6), (0, 0, 0), lens=35, fstop=8)
    x, y, yaw = -3.0, 0.0, 0.0
    for f in range(1, N + 1):
        s = (f - 1) / (N - 1)
        yaw = math.radians(28) * math.sin(math.pi * ease(min(max((s - 0.35) / 0.55, 0), 1)))
        v = 0.045
        x += v * math.cos(yaw)
        y += v * math.sin(yaw)
        t.location, t.rotation_euler = (x, y, 0), (0, 0, yaw)
        t.keyframe_insert("location", frame=f)
        t.keyframe_insert("rotation_euler", frame=f)
        if f % 2 == 1 or f == N:
            key_cam(cam, f, (x - 0.6, -4.2, 0.6), (x, y * 0.5, 0))
            env["sun"].location.x = 1.5 + x
            env["sun"].keyframe_insert("location", frame=f)
    spin(blades, 0.9)
    drift_caustics(env, 1.2)


def shot_11():
    """The torpedo cruises past the camera, propeller turning."""
    t, blades = torpedo_with_prop()
    env = dl3d.underwater(scene, seabed_z=-2.0, haze_start=3, haze_depth=28, specks=2500, speck_box=((-12, -8, -1.9), (14, 8, 4)))
    cam = dl3d.camera(scene, (2.2, -2.6, -0.1), (0, 0, 0), lens=32, fstop=5.6)
    for f in range(1, N + 1):
        s = (f - 1) / (N - 1)
        t.location, t.rotation_euler = (-4.2 + 8.0 * s, 0.0, 0.05 * math.sin(f / 30)), (0, 0, 0)
        t.keyframe_insert("location", frame=f)
        if f % 2 == 1 or f == N:
            key_cam(cam, f, (2.2, -2.6, -0.1), (t.location.x * 0.75, 0, 0))
            env["sun"].location.x = 1.5 + t.location.x
            env["sun"].keyframe_insert("location", frame=f)
    spin(blades, 0.9)
    drift_caustics(env, 1.0)


def shot_12():
    """The glider tips its nose down and glides forward and down, with no propeller."""
    g = dl3d.glider()
    dl3d.sea_surface(8.0)
    env = dl3d.underwater(scene, seabed_z=-60, haze_start=4, haze_depth=45, specks=2500, speck_box=((-10, -10, -12), (14, 10, 7)))
    cam = dl3d.camera(scene, (2.0, -4.6, 0.6), (0, 0, 0), lens=35, fstop=8)
    x, z = 0.0, 0.0
    for f in range(1, N + 1):
        s = (f - 1) / (N - 1)
        pitch = math.radians(22) * ease(min(s / 0.35, 1))
        v = 0.012 + 0.02 * ease(min(s / 0.5, 1))
        x += v * math.cos(pitch)
        z -= v * math.sin(pitch) + 0.002 * ease(min(s / 0.3, 1))
        g.location, g.rotation_euler = (x, 0, z), (0, pitch, 0)
        g.keyframe_insert("location", frame=f)
        g.keyframe_insert("rotation_euler", frame=f)
        if f % 2 == 1 or f == N:
            key_cam(cam, f, (x + 1.2, -4.6, z + 0.6), (x + 0.3, 0, z))
    drift_caustics(env)


def shot_14():
    """Wide view: the glider zig-zags down and up again and again over a long distance."""
    g = dl3d.glider()
    dl3d.sea_surface(8.0)
    env = dl3d.underwater(scene, seabed_z=-60, haze_start=8, haze_depth=70, specks=3000, speck_box=((-25, -25, -20), (25, 10, 7)))
    cam = dl3d.camera(scene, (0, -10, -1.4), (0, 0, -1.4), lens=30, fstop=16)
    cam.data.dof.use_dof = False
    span, depth, legs = 13.0, 5.0, 3
    for f in range(1, N + 1):
        s = (f - 1) / (N - 1)
        x = -span / 2 + span * s
        ph = (s * legs * 2) % 2                  # 0-1 diving, 1-2 climbing
        z = 0.5 - depth * (ph if ph < 1 else 2 - ph)
        pitch = math.radians(26 if ph < 1 else -26)
        g.location, g.rotation_euler = (x, 0, z), (0, pitch, 0)
        g.keyframe_insert("location", frame=f)
        g.keyframe_insert("rotation_euler", frame=f)
        if f % 3 == 1 or f == N:
            key_cam(cam, f, (x * 0.6, -10, -1.4), (x * 0.8, 0, -1.4))
    for fc in g.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    drift_caustics(env)


globals()["shot_" + SHOT]()
dl3d.render_setup(scene, 1920, SAMPLES)
out = os.path.join(HERE, "anim", SHOT)
os.makedirs(os.path.join(out, "frames"), exist_ok=True)
scene.render.image_settings.file_format = "PNG"
if MODE == "test":
    for f in [int(a) for a in args[3:]]:
        scene.frame_set(f)
        scene.render.filepath = os.path.join(out, f"test_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    for f in range(1, N + 1):
        path = os.path.join(out, "frames", f"{f:04d}.png")
        if os.path.exists(path):
            continue
        scene.frame_set(f)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
