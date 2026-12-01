"""Episode 1.1, animated shot 18: the same steady 10 N push, from rest, for 30 s. Hover vehicle against torpedo.

    ../blender/blender.sh -b -P shot_push.py -- test 200      # one frame -> push/test_0200.png
    ../blender/blender.sh -b -P shot_push.py -- render 1 390   # frames -> push/frames/####.png

Positions come from auv-school episodes/L1-01-vehicle-types/run.py coast() (saved in coast.json).
Timeline at 30 fps: frames 1-30 both at rest side by side; 31-330 the 30 s run shown 3 times faster; 331-390 hold.
The camera rides ahead of the torpedo looking back (the seabed moves instead), so the hover vehicle falls back into the distance.
"""
import json
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "blender"))
import dl3d  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
mode = args[0]
WIDTH, SAMPLES, F0, F_RUN, F_END, SPEEDUP = 1920, 24, 30, 300, 390, 3
SEABED = -1.6
run = json.load(open(os.path.join(HERE, "coast.json")))
N = len(run["torpedo"]["x"]) - 1          # samples every 0.1 s


def at(key, frame):
    """Distance travelled (m) by a vehicle at a frame."""
    t = min(max(frame - F0, 0), F_RUN) / 30 * SPEEDUP
    i = t / 0.1
    a = min(int(i), N - 1)
    s = i - a
    xs = run[key]["x"]
    return xs[a] * (1 - s) + xs[a + 1] * s


scene = dl3d.reset()
torp = dl3d.torpedo_auv()
hover, _ = dl3d.hover_vehicle()
env = dl3d.underwater(scene, seabed_z=SEABED, haze_start=3, haze_depth=30, specks=2500,
                      speck_box=((-60, -6, SEABED + 0.1), (40, 8, 4)))
bed_set = env["env"]
rnd = random.Random(11)                    # extra rocks along the whole track so the motion reads
rtex = bpy.data.textures.new("rock2", "CLOUDS")
rtex.noise_scale = 0.6
rock_mat = dl3d.mat("rock2", (0.11, 0.115, 0.11), 0.9, bump=0.5, bump_scale=30)
for _ in range(70):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=rnd.uniform(0.1, 0.45), subdivisions=3,
                                          location=(rnd.uniform(-34, 34), rnd.uniform(-2, 12), SEABED + 0.05))
    r = bpy.context.object
    r.scale = (rnd.uniform(0.8, 1.6), rnd.uniform(0.8, 1.4), rnd.uniform(0.4, 0.8))
    m = r.modifiers.new("rough", "DISPLACE")
    m.texture, m.strength = rtex, 0.25
    bpy.ops.object.shade_smooth()
    r.data.materials.append(rock_mat)
    r.parent = bed_set

bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, SEABED - 0.25))   # far sand beyond the detailed seabed
far = bpy.context.object
far.data.materials.append(dl3d.mat("farsand", (0.24, 0.205, 0.15), 0.95))
far.parent = bed_set

X0 = 25.0                                    # the run starts over seabed x = -25 and ends near x = +24
TORP_Y, HOVER_Y = 0.55, -0.6
cam = dl3d.camera(scene, (2.9, -3.3, 0.45), (-1.6, 0.1, -0.12), lens=28, fstop=8)
dl3d.render_setup(scene, WIDTH, SAMPLES)
scene.frame_start, scene.frame_end = 1, F_END
blades = [o for o in torp.children_recursive if o.name.startswith("blade")]

for f in range(1, F_END + 1):
    xt, xh = at("torpedo", f), at("hover", f)
    bed_set.location = (X0 - xt, 0, 0)
    bed_set.keyframe_insert("location", frame=f)
    torp.location = (0, TORP_Y, 0)
    hover.location = (xh - xt, HOVER_Y, -0.05)
    hover.keyframe_insert("location", frame=f)
    spin = 0.0 if f <= F0 else (f - F0) * 0.9
    for i, b in enumerate(blades):
        b.rotation_euler = (i * 2 * math.pi / 3 + spin, 0, 0)
        b.keyframe_insert("rotation_euler", frame=f)
cmap = env["caustic_map"].inputs["Location"]
for f, x in ((1, 0.0), (F_END, 1.2)):
    cmap.default_value = (x, x * 0.6, 0)
    cmap.keyframe_insert("default_value", frame=f)

out = os.path.join(HERE, "push")
os.makedirs(os.path.join(out, "frames"), exist_ok=True)
if mode == "test":
    for f in [int(a) for a in args[1:]]:
        scene.frame_set(f)
        scene.render.filepath = os.path.join(out, f"test_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    a, b = int(args[1]), int(args[2])
    scene.render.image_settings.file_format = "PNG"
    for f in range(a, b + 1):
        path = os.path.join(out, "frames", f"{f:04d}.png")
        if os.path.exists(path):
            continue
        scene.frame_set(f)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
