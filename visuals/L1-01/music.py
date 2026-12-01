"""Original ambient underwater pad for DepthLoop (synthesised here, no samples, no licence issues).
    python music.py <seconds> <out.wav>
"""
import sys, wave
import numpy as np
SR = 48000
dur = float(sys.argv[1]); out = sys.argv[2]
n = int(dur * SR); t = np.arange(n) / SR
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
# D minor-ish progression, 10 s per chord, voiced low and open
chords = [[38, 50, 57, 62, 65, 69], [34, 46, 53, 58, 62, 69], [41, 48, 53, 57, 60, 64], [36, 48, 55, 60, 64, 67]]
CH = 10.0
L = np.zeros(n); R = np.zeros(n)
rng = np.random.default_rng(3)
for k in range(int(dur / CH) + 2):
    notes = chords[k % 4]
    t0 = k * CH - 2.0                      # 2 s overlap each side for slow crossfades
    a, b = int(max(t0, 0) * SR), int(min(t0 + CH + 4.0, dur) * SR)
    if b <= a: continue
    tt = t[a:b] - t0
    env = np.clip(tt / 3.0, 0, 1) * np.clip((CH + 4.0 - tt) / 3.0, 0, 1)
    env = env * env * (3 - 2 * env)
    for m in notes:
        f = hz(m)
        for side, det in ((L, -0.12), (R, 0.12)):
            ph = rng.uniform(0, 2 * np.pi)
            v = np.zeros(b - a)
            for h, g in ((1, 1.0), (2, 0.35), (3, 0.12)):
                v += g * np.sin(2 * np.pi * (f + det) * h * tt + ph * h)
            lfo = 0.75 + 0.25 * np.sin(2 * np.pi * (0.07 + 0.01 * (m % 5)) * tt + ph)
            side[a:b] += v * env * lfo * (0.6 if m < 45 else 0.32)
# soft "water" noise: filtered noise swells
noise = rng.standard_normal(n)
k = 2400; ker = np.hanning(k); ker /= ker.sum()
wn = np.convolve(noise, ker, mode="same") * 6.0
swell = 0.5 + 0.5 * np.sin(2 * np.pi * t / 13.0)
L += wn * swell * 0.25; R += np.roll(wn, 900) * swell * 0.25
# simple reverb: a few feedback delays
for d, g in ((0.031, 0.35), (0.047, 0.3), (0.071, 0.25), (0.113, 0.2)):
    s = int(d * SR)
    L[s:] += g * R[:-s]; R[s:] += g * L[:-s]
fade = np.clip(t / 3.0, 0, 1) * np.clip((dur - t) / 4.0, 0, 1)
st = np.stack([L * fade, R * fade], 1)
st /= np.abs(st).max() + 1e-9
st *= 0.5
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print("music", dur, out)
