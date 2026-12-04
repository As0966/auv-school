import numpy as np

from auvschool.sim import simulate
from auvschool.sim.hydrostatics import net_buoyancy, righting_moment, righting_stiffness
from auvschool.vehicles import bluerov2_heavy
from auvschool.vehicles.bluerov2 import thrust_from_command


def test_published_values_are_used():
    v = bluerov2_heavy()
    assert np.isclose(v.mass, 13.5)
    assert np.isclose(v.weight, 13.5 * 9.82)
    assert np.isclose(v.buoyancy, 1000 * 9.82 * 0.0134)
    assert np.allclose(v.inertia, [0.26, 0.23, 0.37])
    assert len(v.thruster_pos) == 8


def test_worked_example_from_the_lesson():
    """k = z_g W - z_b B = 0 - (-0.01)(131.6) = 1.32 N m/rad; at 30 degrees the moment is 0.66 N m."""
    v = bluerov2_heavy()
    assert np.isclose(righting_stiffness(v), 0.01 * v.buoyancy)
    assert np.isclose(righting_stiffness(v), 1.316, atol=1e-3)
    assert np.isclose(righting_moment(v, np.radians(30)), 0.658, atol=1e-3)
    assert -1.0 < net_buoyancy(v) < 0.0                      # about 1 N heavy, as built


def test_thrust_map_is_odd_and_about_30_newtons_at_full_command():
    assert np.isclose(thrust_from_command(1.0), 30.4, atol=0.05)
    assert np.isclose(thrust_from_command(-0.5), -thrust_from_command(0.5))
    assert thrust_from_command(0.0) == 0.0


def test_unpowered_vehicle_rights_itself_from_60_degrees():
    v = bluerov2_heavy()
    log = simulate(v, lambda t, eta, nu: np.zeros(6), 15.0, 0.02, eta0=[0, 0, 5, np.radians(60), 0, 0])
    assert abs(np.degrees(log["eta"][-1, 3])) < 2


def test_horizontal_thrusters_vectored_45_deg():
    """All four horizontal thrusters sit at 45 deg and cancel when pushed equally (vectored frame)."""
    v = bluerov2_heavy()
    h = v.thruster_dir[:4]
    assert np.allclose(np.abs(h[:, :2]), 1 / np.sqrt(2))
    assert np.allclose(h.sum(axis=0), 0.0)
