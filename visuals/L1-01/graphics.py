"""Episode 1.1 graphics: opening sting, code-run capture (shot 16), power chart (shot 19), labels, end card base."""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, "gfx")
ST = os.path.join(HERE, "stills")
FD = os.path.expanduser("~/.local/share/fonts/inter/")
F = lambda w, s: ImageFont.truetype(FD + f"InterDisplay-{w}.ttf", s)
NAVY, BLUE, CYAN, AMBER, WHITE = (11, 31, 51), (3, 105, 161), (34, 211, 238), (245, 158, 11), (255, 255, 255)
W, H = 1920, 1080


def still(name, blur=0, dark=0.0):
    im = Image.open(os.path.join(ST, f"S{name}.png")).convert("RGB").resize((W, H), Image.LANCZOS)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    if dark:
        im = Image.blend(im, Image.new("RGB", (W, H), NAVY), dark)
    return im


def encode(d, out, fps=30):
    tmp = out[:-4] + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(d, "%04d.png"),
                    "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], check=True)
    os.replace(tmp, out)


def ease(s):
    s = min(max(s, 0), 1)
    return s * s * (3 - 2 * s)


def sting():
    d = os.path.join(G, "sting"); os.makedirs(d, exist_ok=True)
    bg = still("01b_wide_seabed", blur=6, dark=0.55)
    for f in range(1, 121):
        t = f / 30
        im = bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        a = ease((t - 0.3) / 0.8)
        lw = int(560 * ease((t - 0.1) / 0.9))
        dr.rectangle((W // 2 - lw // 2, 590, W // 2 + lw // 2, 596), fill=CYAN + (255,))
        dr.text((W // 2, 500), "DepthLoop", font=F("Bold", 150), fill=WHITE + (int(255 * a),), anchor="mm")
        b = ease((t - 1.0) / 0.8)
        dr.text((W // 2, 650), "THE AUV SCHOOL", font=F("SemiBold", 46), fill=AMBER + (int(255 * b),), anchor="mm")
        c = ease((t - 1.6) / 0.8)
        dr.text((W // 2, 730), "Lesson 1.1  ·  Every underwater robot, explained", font=F("Medium", 34), fill=(200, 225, 240, int(255 * c)), anchor="mm")
        fade = 1 - ease((t - 3.4) / 0.6)
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
        if fade < 1:
            im = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), im, fade)
        im.save(os.path.join(d, f"{f:04d}.png"))
    encode(d, os.path.join(G, "sting.mp4"))


CODE = open(os.path.join(HERE, "run_output.txt")).read().rstrip("\n").split("\n")


def code16(seconds=12):
    d = os.path.join(G, "code16"); os.makedirs(d, exist_ok=True)
    bg = still("17a_hover_front", blur=10, dark=0.6)
    mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 22)
    lines = ["$ python episodes/L1-01-vehicle-types/run.py"] + CODE
    n = seconds * 30
    for f in range(1, n + 1):
        t = f / 30
        im = bg.copy().convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
        x0, y0, x1, y1 = 230, 120, 1690, 960
        dr.rounded_rectangle((x0, y0, x1, y1), 18, fill=(8, 20, 34, 235), outline=(60, 90, 120, 255), width=2)
        dr.rounded_rectangle((x0, y0, x1, y0 + 44), 18, fill=(20, 40, 62, 255))
        for i, c in enumerate(((237, 106, 94), (245, 191, 79), (98, 197, 84))):
            dr.ellipse((x0 + 22 + i * 30, y0 + 14, x0 + 38 + i * 30, y0 + 30), fill=c)
        dr.text((W // 2, y0 + 22), "auv-school  —  free code on GitHub", font=F("Medium", 22), fill=(170, 195, 215), anchor="mm")
        typed = int(max(0, t - 0.3) * 30)                      # characters of the command typed so far
        shown = 0 if t < 1.9 else min(len(lines) - 1, int((t - 1.9) * 9))
        y = y0 + 64
        for i, ln in enumerate(lines[: shown + 1]):
            txt = ln if i else ln[:typed]
            col = (120, 230, 160) if i == 0 else (220, 232, 240)
            if "6 of 6" in ln or "18.7 m" in ln or "70.4" in ln:
                col = AMBER
            if "1 of 6" in ln or "49.2 m" in ln or "9.9" in ln or "7.1 times" in ln:
                col = CYAN
            dr.text((x0 + 30, y), txt, font=mono, fill=col)
            y += 31
        if (f // 15) % 2 == 0:
            dr.rectangle((x0 + 30 + (mono.getlength(lines[0][:typed]) if shown == 0 else 0), y - (31 if shown == 0 else 0), x0 + 42 + (mono.getlength(lines[0][:typed]) if shown == 0 else 0), y - (6 if shown == 0 else -25)), fill=(120, 230, 160))
        Image.alpha_composite(im, ov).convert("RGB").save(os.path.join(d, f"{f:04d}.png"))
    encode(d, os.path.join(G, "code16.mp4"))


def chart19():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    for fn in ("InterDisplay-Medium.ttf", "InterDisplay-SemiBold.ttf"):
        font_manager.fontManager.addfont(FD + fn)
    plt.rcParams["font.family"] = "Inter Display"
    u = np.linspace(0, 2, 200)
    hov = lambda v: (np.interp(v, [0, .5, 1, 1.5, 2], [0, 6.5, 22.2, 46.9, 80.8])) * v
    tor = lambda v: (np.interp(v, [0, .5, 1, 1.5, 2], [0, 1.4, 3.6, 6.6, 10.4])) * v
    fig = plt.figure(figsize=(12.8, 7.2), dpi=150)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([0.1, 0.14, 0.8, 0.72])
    ax.set_facecolor((11/255, 31/255, 51/255, 0.86))
    ax.plot(u, hov(u), color="#F59E0B", lw=4, label="Hover robot")
    ax.plot(u, tor(u), color="#22D3EE", lw=4, label="Torpedo AUV")
    ax.axvline(1.5, color="white", lw=1, ls=(0, (4, 4)), alpha=0.6)
    ax.plot([1.5], [70.4], "o", color="#F59E0B", ms=12); ax.plot([1.5], [9.9], "o", color="#22D3EE", ms=12)
    ax.annotate("70.4 W", (1.5, 70.4), (1.56, 78), color="#F59E0B", fontsize=24, weight="semibold")
    ax.annotate("9.9 W", (1.5, 9.9), (1.56, 16), color="#22D3EE", fontsize=24, weight="semibold")
    ax.set_xlim(0, 2); ax.set_ylim(0, 170)
    ax.set_xlabel("Cruising speed (m/s)", color="white", fontsize=22)
    ax.set_ylabel("Thrust power needed (W)", color="white", fontsize=22)
    ax.tick_params(colors="white", labelsize=18)
    for s in ax.spines.values(): s.set_color("#5B7083")
    ax.legend(loc="upper left", fontsize=20, facecolor="#0B1F33", edgecolor="#5B7083", labelcolor="white")
    fig.text(0.1, 0.9, "At 1.5 m/s the hover robot needs about 7 times the power", color="white", fontsize=26, weight="semibold")
    fig.text(0.9, 0.04, "School model, illustrative vehicles", color="#A9C1D3", fontsize=16, ha="right")
    p = os.path.join(G, "chart_layer.png"); fig.savefig(p, transparent=True); plt.close(fig)
    bg = still("17b_torpedo_side", blur=8, dark=0.45).convert("RGBA")
    lay = Image.open(p).convert("RGBA").resize((W, H), Image.LANCZOS)
    Image.alpha_composite(bg, lay).convert("RGB").save(os.path.join(G, "chart19.png"))


def label(text, sub=None, name=None):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    f1, f2 = F("SemiBold", 44), F("Medium", 28)
    w = max(dr.textlength(text, font=f1), dr.textlength(sub or "", font=f2)) + 70
    h = 96 if sub else 74
    dr.rounded_rectangle((72, H - 110 - h, 72 + w, H - 110), 14, fill=NAVY + (200,))
    dr.rectangle((72, H - 110 - h, 80, H - 110), fill=AMBER + (255,))
    dr.text((104, H - 110 - h + 14), text, font=f1, fill=WHITE)
    if sub:
        dr.text((104, H - 110 - h + 64), sub, font=f2, fill=(190, 215, 230))
    ov.save(os.path.join(G, f"label_{name}.png"))


LABELS = {
    "15a": ("Work-class ROV", "tethered · arms and tools"), "15b": ("Survey AUV", "no cable · follows its own plan"),
    "15c": ("Underwater glider", "no propeller · weeks at sea"), "15d": ("The school's hover robot", "8 thrusters · moves 6 ways"),
    "06": ("ROV", "the tether brings power down, video up"), "08": ("Sizes compared", "scale bar 2 m"),
    "17a": ("Hover robot", "pushes in 6 of 6 directions"), "17b": ("Torpedo AUV", "pushes in 1 of 6 directions"),
    "21": ("Survey AUV", "mapping the seabed with sonar"), "22": ("Gliders", "spread out to watch the ocean"),
    "20a": ("Pipeline inspection", None), "20b": ("Offshore wind foundation", None), "23a": ("Fish-farm net check", None),
    "23b": ("Search on the seabed", None), "24a": ("Work at a subsea well", None),
}

if __name__ == "__main__":
    what = sys.argv[1:] or ["sting", "code16", "chart19", "labels"]
    if "sting" in what: sting()
    if "code16" in what: code16()
    if "chart19" in what: chart19()
    if "labels" in what:
        for k, (a, b) in LABELS.items():
            label(a, b, k)
    print("graphics done", what)
