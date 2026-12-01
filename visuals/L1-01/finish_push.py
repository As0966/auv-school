"""Shot 18 finishing: encode the clean clip, then draw the readout overlay and encode the annotated clip.
    ~/depthloop/.venv/bin/python finish_push.py
"""
import json
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "push")
F0, F_RUN, F_END, SPEEDUP = 30, 300, 390, 3
run = json.load(open(os.path.join(HERE, "coast.json")))
N = len(run["torpedo"]["x"]) - 1
FD = os.path.expanduser("~/.local/share/fonts/inter/")
f_title = ImageFont.truetype(FD + "InterDisplay-SemiBold.ttf", 40)
f_row = ImageFont.truetype(FD + "InterDisplay-SemiBold.ttf", 34)
f_small = ImageFont.truetype(FD + "InterDisplay-Medium.ttf", 26) if os.path.exists(FD + "InterDisplay-Medium.ttf") else ImageFont.truetype(FD + "InterDisplay-SemiBold.ttf", 26)
AMBER, CYAN, WHITE = (245, 158, 11), (34, 211, 238), (255, 255, 255)


def tsim(f):
    return min(max(f - F0, 0), F_RUN) / 30 * SPEEDUP


def at(key, f):
    i = tsim(f) / 0.1
    a = min(int(i), N - 1)
    s = i - a
    xs = run[key]["x"]
    return xs[a] * (1 - s) + xs[a + 1] * s


def panel(d, box, alpha=150):
    d.rounded_rectangle(box, 14, fill=(11, 31, 51, alpha))


def ffmpeg(pattern, out):
    tmp = out[:-4] + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", pattern, "-c:v", "libx264",
                    "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], check=True)
    os.replace(tmp, out)


ffmpeg(os.path.join(P, "frames", "%04d.png"), os.path.join(HERE, "Push3D_clean.mp4"))
os.makedirs(os.path.join(P, "annotated"), exist_ok=True)
for f in range(1, F_END + 1):
    im = Image.open(os.path.join(P, "frames", f"{f:04d}.png")).convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    xh, xt = at("hover", f), at("torpedo", f)
    panel(d, (48, 44, 690, 300))
    d.text((76, 66), "Same 10 N push, from rest", font=f_title, fill=WHITE)
    d.text((76, 122), f"time  {tsim(f):4.1f} s  of 30 s", font=f_small, fill=(190, 215, 230))
    for y, col, name, x in ((170, AMBER, "Hover robot", xh), (226, CYAN, "Torpedo AUV", xt)):
        d.ellipse((78, y + 10, 98, y + 30), fill=col)
        d.text((114, y), name, font=f_row, fill=WHITE)
        d.text((600, y), f"{x:5.1f} m", font=f_row, fill=col, anchor="ra")
    if f > F0 + F_RUN:
        a = min((f - F0 - F_RUN) / 15, 1.0)
        panel(d, (48, 318, 690, 384), int(150 * a))
        d.text((76, 332), f"Torpedo goes {xt / xh:.1f} times as far", font=f_row, fill=(255, 255, 255, int(255 * a)))
    note = "Shown 3x faster  ·  illustrative vehicles, school model"
    w = d.textlength(note, font=f_small)
    panel(d, (1920 - w - 92, 990, 1872, 1040))
    d.text((1920 - w - 70, 1000), note, font=f_small, fill=(210, 225, 235))
    Image.alpha_composite(im, ov).convert("RGB").save(os.path.join(P, "annotated", f"{f:04d}.png"))
ffmpeg(os.path.join(P, "annotated", "%04d.png"), os.path.join(HERE, "Push3D_annotated.mp4"))
print("done")
