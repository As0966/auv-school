# Visuals: the 3D scenes behind the videos

Every vehicle, seabed and animation in the DepthLoop videos is built from these scripts with Blender (4.2 or newer, rendered with Cycles on a CPU). Nothing is stock footage.

| Path | What it is |
| --- | --- |
| `blender/dl3d.py` | The 3D kit: hover robot, torpedo AUV, glider, work-class ROV, ship, sea surface, seabed with light shafts and haze, wellhead, pipeline, wind-turbine monopile, fish-farm net pen, scale bar |
| `blender/blender.sh` | Runs Blender (set `BLENDER=/path/to/blender` if needed) |
| `L1-01/stills_L1-01.py` | The 22 still pictures of lesson 1.1 (`render_stills.sh` renders them all) |
| `L1-01/anim_L1-01.py` | The animated shots of lesson 1.1: dive from the surface, orbit, ROV lowered on its tether, six ways to move, torpedo, glider glide and zig-zag |
| `L1-01/shot_push.py`, `finish_push.py` | The 10 N push test, driven by `coast.json` (from `episodes/L1-01-vehicle-types/run.py`), and its readout overlay |
| `L1-01/graphics.py` | Title card, code capture, power chart and labels (needs the Inter Display font) |
| `L1-01/music.py` | The background music, synthesised from scratch with NumPy |

## Examples

```bash
cd visuals/L1-01
../blender/blender.sh -b -P stills_L1-01.py -- 15d_hero_hover 1920 64    # one still -> stills/S15d_hero_hover.png
../blender/blender.sh -b -P anim_L1-01.py -- 9 180 test 1 45 90           # three test frames of the six-ways shot
../blender/blender.sh -b -P shot_push.py -- test 200                      # one frame of the push test
python music.py 60 music.wav                                              # one minute of the music bed
```

Rendered images and frames are not stored in the repository. All of this is MIT licensed like the rest of the repo.
