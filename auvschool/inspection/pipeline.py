"""Subsea pipeline inspection: seabed, pipe, laser profile, circle fit, free spans, VIV screening.

Coordinates: x along the pipe (m), y across it (m), z UP (m, seabed around 0).
Everything here is textbook geometry and beam theory; the example pipe is illustrative
(a standard 12.75 in x 0.5 in steel line pipe size), not a real pipeline's data.

Free-span screening follows the simplified criterion of DNV-RP-F105 (2006, sec. 1.7.3):
a span mode may be excited when the reduced velocity V_R = U / (f_1 D) exceeds 1 (in-line)
or 2 (cross-flow).
"""
from dataclasses import dataclass

import numpy as np

RHO_SEA = 1025.0          # sea water density, kg/m^3
STROUHAL = 0.2            # Strouhal number of a circular cylinder (subcritical flow)


@dataclass
class Pipe:
    D: float = 0.3239      # outer diameter, m (12.75 in)
    t: float = 0.0127      # wall thickness, m (0.5 in)
    E: float = 207e9       # Young's modulus of steel, Pa
    rho_steel: float = 7850.0
    rho_content: float = 0.0   # gas line: contents neglected
    Ca: float = 1.0        # added-mass coefficient

    @property
    def d(self):
        return self.D - 2 * self.t

    @property
    def I(self):
        """Second moment of area, m^4."""
        return np.pi / 64 * (self.D**4 - self.d**4)

    @property
    def m_e(self):
        """Effective mass per metre: steel + contents + added water mass, kg/m."""
        steel = self.rho_steel * np.pi / 4 * (self.D**2 - self.d**2)
        content = self.rho_content * np.pi / 4 * self.d**2
        added = self.Ca * RHO_SEA * np.pi / 4 * self.D**2
        return steel + content + added


def natural_frequency(pipe, L):
    """First bending frequency of a span of length L, pinned at both ends (Hz).
    Euler-Bernoulli beam: f_1 = (pi / 2) * sqrt(E I / (m_e L^4))."""
    return np.pi / 2 * np.sqrt(pipe.E * pipe.I / (pipe.m_e * L**4))


def viv_screen(pipe, L, U):
    """Shedding frequency, span frequency, reduced velocity and the DNV-RP-F105 (2006) flags."""
    f_s = STROUHAL * U / pipe.D
    f_1 = natural_frequency(pipe, L)
    V_R = U / (f_1 * pipe.D)
    return dict(f_s=f_s, f_1=f_1, V_R=V_R, in_line=V_R > 1.0, cross_flow=V_R > 2.0)


def critical_length(pipe, U, V_R_limit):
    """Span length at which V_R reaches V_R_limit (m): solve U / (f_1(L) D) = V_R_limit."""
    f_needed = U / (V_R_limit * pipe.D)
    return (np.pi / (2 * f_needed)) ** 0.5 * (pipe.E * pipe.I / pipe.m_e) ** 0.25


def seabed(x, hollows=True, seed=4):
    """Seabed height z_s(x) (m): gentle sand waves, plus three scour hollows dug by the current."""
    rng = np.random.default_rng(seed)
    z = 0.08 * np.sin(2 * np.pi * x / 37.0) + 0.04 * np.sin(2 * np.pi * x / 11.0 + rng.uniform(0, 6))
    if hollows:
        for c, w, depth in HOLLOWS:
            z = z - depth * np.exp(-0.5 * ((x - c) / (w / 2.5)) ** 2)
    return z


# centre (m), width (m), depth (m) of each scour hollow under the pipe
HOLLOWS = ((40.0, 8.0, 0.55), (95.0, 14.0, 0.75), (150.0, 6.0, 0.30))


def pipe_bottom(x):
    """Height of the pipe's lowest point (m): it was laid on the sand waves; the current later
    scoured hollows away under it, so over a hollow the pipe hangs free (a free span)."""
    return seabed(x, hollows=False)
