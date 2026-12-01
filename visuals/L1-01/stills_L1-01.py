"""Episode 1.1 still shots (the ones that do not depend on the narration).

    ../blender/blender.sh -b -P stills_L1-01.py -- <shot> [width] [samples]
    ./render_stills.sh            # all of them, skipping finished ones

Stills are rendered 2560 wide so the edit can add a slow camera move (crop and push-in) without losing sharpness.
Shot numbers match the shot list in the episode 1.1 script doc.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "blender"))
import bpy  # noqa: E402
import dl3d  # noqa: E402

SHOTS = {}


def shot(name):
    def reg(f):
        SHOTS[name] = f
        return f
    return reg


def hide_shafts():
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "shaft":
            o.hide_render = True


WIDE = dict(seabed_z=-2.6, haze_start=6, haze_depth=40, speck_box=((-10, -8, -2.5), (8, 8, 6)))


@shot("01a_wellhead")
def s01a(scene):
    dl3d.wellhead()
    dl3d.underwater(scene, **WIDE)
    dl3d.camera(scene, (6.0, -6.5, 0.6), (0, 0, -0.9), lens=32, fstop=11)


@shot("01b_wide_seabed")
def s01b(scene):
    dl3d.underwater(scene, seabed_z=-2.6, haze_start=4, haze_depth=60, specks=900, speck_box=((-30, -20, -2.5), (6, 20, 4)))
    dl3d.camera(scene, (6.0, -1.0, 1.5), (-20, 2, -2.4), lens=24, fstop=16)


@shot("01c_open_ocean")
def s01c(scene):
    dl3d.sea_surface(8.0)
    dl3d.underwater(scene, seabed_z=-60, haze_start=4, haze_depth=45, specks=1500, speck_box=((-25, -15, -10), (6, 15, 7)))
    dl3d.camera(scene, (6.0, -2.0, -2.0), (-20, 3, 9.5), lens=24, fstop=16)


@shot("03_title_hover")
def s03(scene):
    h, _ = dl3d.hover_vehicle()
    h.rotation_euler = (0, 0, math.radians(-12))
    dl3d.underwater(scene, speck_box=((-3, -3, -2.5), (2.5, 3, 2)))
    dl3d.camera(scene, (1.7, -0.55, 0.12), (0, 0.12, 0.03), lens=55, fstop=4)


@shot("05_ship_surface")
def s05(scene):
    dl3d.ship(z_waterline=6.0)
    dl3d.sea_surface(6.0)
    dl3d.underwater(scene, seabed_z=-14.0, haze_start=10, haze_depth=60, specks=900, speck_box=((-14, -8, -10), (6, 10, 5)))
    hide_shafts()
    dl3d.camera(scene, (6.5, -9.5, -8.0), (-2.0, 1.2, 1.5), lens=22, fstop=11)


@shot("06_ship_rov_tether")
def s06(scene):
    dl3d.ship(z_waterline=6.0)
    dl3d.sea_surface(6.0)
    r = dl3d.work_rov()
    dl3d.work_rov_details(r)
    r.location = (-2.0, 1.5, -4.5)
    # tether from the ROV's termination up to the ship's side, where the winch cable comes over the rail
    dl3d.tether([(-2.5, 1.5, -3.6), (-3.1, 2.0, -0.8), (-2.6, 2.9, 2.2), (-1.5, 3.4, 5.9), (-1.2, 3.5, 6.6)], 0.035)
    dl3d.underwater(scene, seabed_z=-14.0, haze_start=10, haze_depth=60, specks=900, speck_box=((-14, -8, -10), (6, 10, 5)))
    hide_shafts()
    dl3d.camera(scene, (6.5, -9.5, -8.0), (-2.0, 1.2, 0.0), lens=22, fstop=11)


@shot("08_size_scale")
def s08(scene):
    h, _ = dl3d.hover_vehicle()
    h.location = (2.2, 0, -2.6 + 0.13)
    r = dl3d.work_rov()
    dl3d.work_rov_details(r)
    r.location = (-0.6, 0, -2.6 + 0.84)
    dl3d.scale_bar((3.4, 0.6, -2.6))
    dl3d.underwater(scene, **WIDE)
    dl3d.camera(scene, (5.0, -7.0, -1.0), (0.8, 0, -1.6), lens=32, fstop=11)


@shot("13_glider_wide")
def s13(scene):
    g = dl3d.glider()
    g.location, g.rotation_euler = (1.0, 0.6, 0.2), (0, math.radians(18), math.radians(25))
    dl3d.sea_surface(8.0)
    dl3d.underwater(scene, seabed_z=-60, haze_start=4, haze_depth=45, specks=1500, speck_box=((-25, -15, -10), (6, 15, 7)))
    dl3d.camera(scene, (5.0, -2.6, -1.4), (0.5, 0.6, 1.4), lens=28, fstop=11)


@shot("15a_hero_workrov")
def s15a(scene):
    r = dl3d.work_rov()
    dl3d.work_rov_details(r)
    dl3d.tether([(-0.5, 0, 1.0), (-0.6, 0.3, 2.5), (-0.2, 0.9, 5.0), (0.6, 1.5, 9.0)], 0.03)
    dl3d.underwater(scene, seabed_z=-2.2, haze_start=4, haze_depth=30, speck_box=((-8, -4, -2), (5, 9, 4)))
    dl3d.camera(scene, (5.4, -5.0, 0.7), (0, 0, 0.1), lens=40, fstop=8)


@shot("15b_hero_torpedo")
def s15b(scene):
    dl3d.torpedo_auv()
    dl3d.underwater(scene, speck_box=((-4, -1.5, -1.5), (3, 5, 2)))
    dl3d.camera(scene, (1.9, -2.6, 0.55), (-0.1, 0, 0.0), lens=45)


@shot("15c_hero_glider")
def s15c(scene):
    g = dl3d.glider()
    g.rotation_euler = (0, 0.3, 0)
    dl3d.underwater(scene, speck_box=((-4, -1.5, -1.5), (3, 5, 2)))
    dl3d.camera(scene, (2.2, -2.9, 0.9), (-0.1, 0, 0.0), lens=45)


@shot("15d_hero_hover")
def s15d(scene):
    dl3d.hover_vehicle()
    dl3d.underwater(scene)
    dl3d.camera(scene, (1.55, -0.95, 0.38), (0, 0, 0.04))


@shot("17a_hover_front")
def s17a(scene):
    dl3d.hover_vehicle()
    dl3d.underwater(scene, speck_box=((-3, -3, -2.5), (2.5, 3, 2)))
    dl3d.camera(scene, (1.6, -1.3, 0.55), (0, 0, 0.0), lens=45, fstop=5.6)


@shot("17b_torpedo_side")
def s17b(scene):
    dl3d.torpedo_auv()
    dl3d.underwater(scene, speck_box=((-4, -4, -1.5), (3, 2, 2)))
    dl3d.camera(scene, (0.0, -3.6, 0.3), (-0.05, 0, 0.0), lens=40, fstop=5.6)


@shot("20a_pipeline")
def s20a(scene):
    dl3d.pipeline()
    h, _ = dl3d.hover_vehicle()
    h.location, h.rotation_euler = (1.5, 0.9, -1.6), (0, 0, -1.5708)
    dl3d.underwater(scene, seabed_z=-2.6, haze_start=3, haze_depth=28, speck_box=((-6, -4, -2.5), (6, 4, 2)))
    dl3d.camera(scene, (3.4, -1.9, -1.6), (-1.0, 0.6, -2.0), lens=28, fstop=8)


@shot("20b_monopile")
def s20b(scene):
    dl3d.monopile(x=-4.0, y=3.0)
    h, _ = dl3d.hover_vehicle()
    h.location, h.rotation_euler = (0.2, -0.6, 0.4), (0, 0, math.radians(140))
    dl3d.underwater(scene, **WIDE)
    dl3d.camera(scene, (3.4, -4.6, 0.6), (-1.6, 1.0, 1.4), lens=26, fstop=11)


@shot("21_torpedo_mapping")
def s21(scene):
    t = dl3d.torpedo_auv()
    t.location, t.rotation_euler = (0, 0, -0.6), (0, 0, math.radians(20))
    dl3d.underwater(scene, seabed_z=-2.6, haze_start=4, haze_depth=40, specks=900, speck_box=((-12, -6, -2.5), (6, 6, 3)))
    dl3d.camera(scene, (3.2, -4.2, 0.9), (-0.8, 0.6, -1.2), lens=30, fstop=11)


@shot("22_gliders_spread")
def s22(scene):
    for x, y, z, yaw in ((0.5, 0.5, 0.3, 25), (-5, 4, 1.8, 35), (-11, -3, 2.6, 10)):
        g = dl3d.glider()
        g.location, g.rotation_euler = (x, y, z), (0, math.radians(20), math.radians(yaw))
    dl3d.sea_surface(8.0)
    dl3d.underwater(scene, seabed_z=-60, haze_start=4, haze_depth=45, specks=1500, speck_box=((-25, -15, -10), (6, 15, 7)))
    dl3d.camera(scene, (5.0, -2.6, -1.6), (-3.0, 1.0, 3.2), lens=24, fstop=16)


@shot("23a_netpen")
def s23a(scene):
    dl3d.net_pen()
    h, _ = dl3d.hover_vehicle()
    h.location, h.rotation_euler = (4.9, -1.5, -1.0), (0, 0, 2.6)
    dl3d.underwater(scene, **WIDE)
    dl3d.camera(scene, (2.2, -6.5, -0.6), (5.0, 1.0, -0.6), lens=30, fstop=8)


@shot("23b_seabed_object")
def s23b(scene):
    dl3d.seabed_object(loc=(0, 0))
    t = dl3d.torpedo_auv()
    t.location = (-0.4, 0.3, -1.2)
    dl3d.underwater(scene, seabed_z=-2.6, haze_start=3, haze_depth=25, speck_box=((-5, -4, -2.5), (5, 4, 2)))
    dl3d.camera(scene, (2.6, -2.6, -1.1), (-0.3, 0.2, -1.8), lens=30, fstop=8)


@shot("24a_wellhead_rov")
def s24a(scene):
    dl3d.wellhead()
    r = dl3d.work_rov()
    dl3d.work_rov_details(r)
    r.location, r.rotation_euler = (0.2, -3.9, -0.6), (0, 0, 1.5708)
    dl3d.tether([(-0.3, -3.9, 0.5), (-0.6, -3.5, 2.0), (-0.2, -2.8, 4.5), (0.6, -2.0, 9.0)], 0.03)
    dl3d.underwater(scene, **WIDE)
    dl3d.camera(scene, (6.5, -7.5, 1.2), (0, -1.5, -0.8), lens=30, fstop=11)


@shot("25_pipeline_haze")
def s25(scene):
    dl3d.pipeline(length=120.0, x0=-110.0)
    dl3d.underwater(scene, seabed_z=-2.6, haze_start=3, haze_depth=45, specks=900, speck_box=((-20, -4, -2.5), (6, 4, 2)))
    dl3d.camera(scene, (3.0, -0.9, -1.7), (-30, 0.0, -2.2), lens=30, fstop=11)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    name = args[0]
    width = int(args[1]) if len(args) > 1 else 2560
    samples = int(args[2]) if len(args) > 2 else 64
    scene = dl3d.reset()
    SHOTS[name](scene)
    dl3d.render_setup(scene, width, samples)
    out = os.path.join(HERE, "stills" if width >= 1920 else "previews")
    os.makedirs(out, exist_ok=True)
    scene.render.filepath = os.path.join(out, f"S{name}.png")
    bpy.ops.render.render(write_still=True)
