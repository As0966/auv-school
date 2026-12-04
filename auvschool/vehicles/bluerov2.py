"""BlueROV2 Heavy with PUBLISHED, experimentally identified parameters.

Source (open access, CC BY 4.0):
    M. von Benzon, F. F. Sørensen, E. Uth, J. Jouffroy, J. Liniger, S. Pedersen,
    "An Open-Source Benchmark Simulator: Control of a BlueROV2 Underwater Robot",
    Journal of Marine Science and Engineering 10(12), 1898, 2022.
    https://doi.org/10.3390/jmse10121898   (all numbers below are from its Table A1)

Notes from the paper:
  * mass and displaced volume were measured; the centre of buoyancy comes from CAD,
    1 cm above the centre of gravity, which is the body origin.
  * heave added mass was estimated with a method whose assumptions the Heavy frame
    does not fully meet, so that one value is less certain.
  * thrust per T200 thruster follows the paper's fitted force map; at full command
    it gives about 30 N in the paper's test.

Units: SI. z points down, so "above" means negative z.
"""
import numpy as np

from ..sim.model import Vehicle

G = 9.82            # value used in the paper
RHO = 1000.0        # fresh water, as in the paper's test facility


def _rotz(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def thrust_from_command(v):
    """Force (N) of one T200 for a normalised command v in [-1, 1] (paper, eq. 18)."""
    v = np.clip(v, -1.0, 1.0)
    return -140.3 * v**9 + 389.9 * v**7 - 404.1 * v**5 + 176.0 * v**3 + 8.9 * v


def bluerov2_heavy():
    mass, volume = 13.5, 0.0134
    # thruster layout (Table A1)
    h_pos = [_rotz(a) @ [0.156, 0.111, 0.085] for a in (0.0, 5.05, 1.91, np.pi)]
    # Table A1 prints beta_3 = 3*pi/4, which would turn thruster 3 sideways (0, 1, 0). The real frame mounts all
    # four horizontal T200s at 45 deg, point-symmetric (thruster 3 mirrors thruster 2), so beta_3 = 3*pi/2 here.
    h_dir = [_rotz(b) @ [1 / np.sqrt(2), -1 / np.sqrt(2), 0.0] for b in (0.0, np.pi / 2, 3 * np.pi / 2, np.pi)]
    v_pos = [_rotz(g) @ [0.120, 0.218, 0.0] for g in (0.0, 4.15, 1.01, np.pi)]
    v_dir = [np.array([0.0, 0.0, -1.0])] * 4
    return Vehicle(
        name="BlueROV2 Heavy",
        mass=mass,
        inertia=np.array([0.26, 0.23, 0.37]),
        added_mass=np.array([6.36, 7.12, 18.68, 0.189, 0.135, 0.222]),
        lin_damping=np.array([13.7, 0.0, 33.0, 0.0, 0.8, 0.0]),
        quad_damping=np.array([141.0, 217.0, 190.0, 1.19, 0.47, 1.5]),
        weight=mass * G,                       # 132.6 N
        buoyancy=RHO * G * volume,             # 131.6 N: about 1 N heavy in fresh water
        r_g=np.array([0.0, 0.0, 0.0]),
        r_b=np.array([0.0, 0.0, -0.01]),       # 1 cm above the centre of gravity
        thruster_pos=np.array(h_pos + v_pos),
        thruster_dir=np.array(h_dir + v_dir),
        max_thrust=float(thrust_from_command(1.0)),
    )
