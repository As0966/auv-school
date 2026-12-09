"""Line-of-sight (LOS) guidance for following a straight pipeline (kinematic demo).

Textbook method (Fossen, Handbook of Marine Craft Hydrodynamics and Motion Control, 2nd ed.,
2021, chapter on guidance systems): steer toward a point a look-ahead distance Delta further along the pipe,

    psi_d = psi_pipe - atan(e / Delta)

e      cross-track error: sideways distance from the pipe, + to the right of the pipe direction (m)
Delta  look-ahead distance (m)
psi_d  desired heading (rad)

The vehicle model here is KINEMATIC only (constant speed, heading follows psi_d with a first-order
lag): it shows the guidance law, not vehicle dynamics. Label it as such on screen.
"""
import numpy as np


def los_heading(e, psi_pipe, delta):
    """Desired heading for cross-track error e (m) and look-ahead delta (m)."""
    if delta <= 0:
        raise ValueError("look-ahead distance must be positive")
    return psi_pipe - np.arctan2(e, delta)


def track_pipe(e0, delta, speed=1.0, psi0=0.0, T_psi=2.0, dt=0.05, distance=200.0, psi_pipe=0.0):
    """Fly along a straight pipe (heading psi_pipe) starting e0 metres off it.

    Heading obeys T_psi * dpsi/dt = psi_d - psi (first-order lag, T_psi in s). Returns a dict of
    arrays: s (along-track distance, m), e (cross-track error, m), psi (heading, rad).
    """
    n = int(round(distance / (speed * dt)))
    s, e, psi = np.zeros(n + 1), np.zeros(n + 1), np.zeros(n + 1)
    e[0], psi[0] = e0, psi0
    for k in range(n):
        psi_d = los_heading(e[k], psi_pipe, delta)
        psi[k + 1] = psi[k] + dt * (psi_d - psi[k]) / T_psi
        s[k + 1] = s[k] + dt * speed * np.cos(psi[k] - psi_pipe)
        e[k + 1] = e[k] + dt * speed * np.sin(psi[k] - psi_pipe)
    return {"s": s, "e": e, "psi": psi}
