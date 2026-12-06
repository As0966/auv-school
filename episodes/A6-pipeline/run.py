"""Episode A6: How robots inspect a subsea pipeline.

An AUV flies 3 m above a 200 m stretch of pipeline and scans it with a laser line every 0.25 m.
At each station it fits a circle to the laser points on the pipe, measures the gap between the
pipe and the seabed, and joins the stations with a gap into free spans. For each span it screens
vortex-induced vibration (VIV) with the simplified criterion of DNV-RP-F105 (2006, sec. 1.7.3).

The pipe is an illustrative 12.75 in x 0.5 in steel gas line; the seabed is made up (sand waves
plus three scour hollows). The method, the beam formula and the criterion are the real ones.

Run from the repository root:
    python episodes/A6-pipeline/run.py              # span table for a 0.5 m/s current
    python episodes/A6-pipeline/run.py --current 1.0
    python episodes/A6-pipeline/run.py --plot       # saves spans.png (needs matplotlib)
"""
import argparse
import pathlib

import numpy as np

from auvschool.inspection import (Pipe, critical_length, find_spans, measure_gap, pipe_bottom,
                                  scan, seabed, viv_screen)

HERE = pathlib.Path(__file__).parent


def survey(pipe, dx=0.25, length=200.0, seed=1):
    """Fly the pipe: laser scan + circle fit at every station. Returns x, measured gap, true gap."""
    rng = np.random.default_rng(seed)
    xs = np.arange(0.0, length + 1e-9, dx)
    gaps = np.array([measure_gap(*scan(x, pipe, offset=0.05 * np.sin(x / 7.0), rng=rng), pipe)["gap"] for x in xs])
    return xs, gaps, pipe_bottom(xs) - seabed(xs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--current", type=float, default=0.5, help="current speed at the pipe, m/s")
    ap.add_argument("--plot", action="store_true")
    a = ap.parse_args()
    pipe = Pipe()
    xs, gaps, truth = survey(pipe)
    print(f"Pipe: D = {pipe.D:.4f} m, wall {pipe.t * 1000:.1f} mm, effective mass {pipe.m_e:.1f} kg/m")
    print(f"Laser gap error: max {1000 * np.max(np.abs(gaps - truth)):.1f} mm over {len(xs)} stations")
    print(f"Current U = {a.current} m/s -> vortex shedding f_s = St U / D = {0.2 * a.current / pipe.D:.3f} Hz")
    print(f"Critical span length: in-line {critical_length(pipe, a.current, 1.0):.1f} m, "
          f"cross-flow {critical_length(pipe, a.current, 2.0):.1f} m\n")
    print(f"{'span':>4} {'from (m)':>9} {'length (m)':>11} {'max gap (m)':>12} {'f_1 (Hz)':>9} {'V_R':>6}  verdict")
    for i, s in enumerate(find_spans(xs, gaps), 1):
        v = viv_screen(pipe, s["length"], a.current)
        verdict = "CROSS-FLOW VIV risk" if v["cross_flow"] else "in-line VIV risk" if v["in_line"] else "ok"
        print(f"{i:>4} {s['start']:>9.2f} {s['length']:>11.2f} {s['max_gap']:>12.3f} {v['f_1']:>9.3f} {v['V_R']:>6.2f}  {verdict}")
    if a.plot:
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(10, 3.2))
        ax.plot(xs, seabed(xs), color="#C2A46B", label="seabed")
        ax.plot(xs, pipe_bottom(xs), color="#0B1F33", label="pipe (bottom)")
        ax.plot(xs, seabed(xs) + gaps, ".", ms=1.5, color="#F59E0B", label="laser: seabed + measured gap")
        ax.set_xlabel("distance along the pipe (m)"); ax.set_ylabel("height (m)"); ax.legend(loc="lower right")
        fig.tight_layout(); fig.savefig(HERE / "spans.png", dpi=150)
        print(f"\nsaved {HERE / 'spans.png'}")


if __name__ == "__main__":
    main()
