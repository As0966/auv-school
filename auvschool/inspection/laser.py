"""A downward-looking laser line scanner over a pipe: simulated profile, circle fit, gap and spans.

The scanner sits on the AUV at height h above the seabed and fans N beams across the pipe
(swath 50 degrees, like the 2G Robotics ULS-500 used for pipeline inspection). Each beam
returns the nearest hit: the pipe (a circle) or the seabed (flat across the pipe at this x).
"""
import numpy as np

from .pipeline import pipe_bottom, seabed


def scan(x, pipe, h=3.0, offset=0.0, swath_deg=50.0, n=400, noise=0.001, rng=None):
    """Laser profile at station x: (y, z) points in metres. offset = AUV cross-track error (m)."""
    rng = np.random.default_rng(0) if rng is None else rng
    z_s, z_b = float(seabed(x)), float(pipe_bottom(x))
    r = pipe.D / 2
    cy, cz = 0.0, z_b + r                        # pipe centre
    oy, oz = offset, z_s + h                     # scanner position
    a = np.radians(np.linspace(-swath_deg / 2, swath_deg / 2, n))
    dy, dz = np.sin(a), -np.cos(a)               # unit ray directions (down and sideways)
    t_sea = (z_s - oz) / dz                      # ray hits the seabed plane
    py, pz = oy - cy, oz - cz                    # ray vs circle: |p + t d|^2 = r^2
    b = py * dy + pz * dz
    disc = b**2 - (py**2 + pz**2 - r**2)
    t_pipe = np.where(disc > 0, -b - np.sqrt(np.clip(disc, 0, None)), np.inf)
    t_pipe = np.where(t_pipe > 0, t_pipe, np.inf)
    t = np.minimum(t_sea, t_pipe) + rng.normal(0.0, noise, n)
    return oy + t * dy, oz + t * dz


def fit_circle(y, z):
    """Least-squares circle through points (Kasa fit): returns centre (yc, zc) and radius r."""
    A = np.column_stack([y, z, np.ones_like(y)])
    sol, *_ = np.linalg.lstsq(A, -(y**2 + z**2), rcond=None)
    yc, zc = -sol[0] / 2, -sol[1] / 2
    return yc, zc, np.sqrt(yc**2 + zc**2 - sol[2])


def measure_gap(y, z, pipe):
    """Seabed height beside the pipe, fitted pipe circle and the gap under the pipe (m)."""
    side = np.abs(y - np.median(y)) > 1.5 * pipe.D        # beams that miss the pipe
    z_sea = float(np.median(z[side]))
    on_pipe = z > z_sea + 0.02
    yc, zc, r = fit_circle(y[on_pipe], z[on_pipe])
    return dict(z_seabed=z_sea, yc=yc, zc=zc, r=r, gap=(zc - r) - z_sea)


def find_spans(xs, gaps, min_gap=0.05):
    """Free spans along the pipe: runs of stations with gap > min_gap. Returns start, end, length, max gap."""
    spans, start = [], None
    for i, g in enumerate(gaps):
        if g > min_gap and start is None:
            start = i
        if (g <= min_gap or i == len(gaps) - 1) and start is not None:
            end = i if g > min_gap else i - 1
            spans.append(dict(start=xs[start], end=xs[end], length=xs[end] - xs[start],
                              max_gap=float(np.max(gaps[start:end + 1]))))
            start = None
    return spans
