import numpy as np
import pytest

from auvschool.inspection.guidance import los_heading, track_pipe


def test_worked_example_from_the_lesson():
    # e = 2 m, Delta = 10 m -> steer atan(0.2) = 11.3 deg toward the pipe
    assert np.isclose(np.degrees(los_heading(2.0, 0.0, 10.0)), -11.31, atol=0.01)


def test_on_the_pipe_means_steer_along_it():
    assert los_heading(0.0, 0.7, 10.0) == pytest.approx(0.7)


def test_error_on_the_other_side_steers_the_other_way():
    assert los_heading(-3.0, 0.0, 10.0) == pytest.approx(-los_heading(3.0, 0.0, 10.0))


def test_vehicle_converges_onto_the_pipe():
    r = track_pipe(e0=5.0, delta=10.0)
    assert abs(r["e"][-1]) < 0.05


def test_shorter_look_ahead_turns_in_faster_but_overshoots_more():
    near, far = track_pipe(5.0, delta=4.0), track_pipe(5.0, delta=20.0)
    first_below = lambda r: r["s"][np.argmax(np.abs(r["e"]) < 0.5)]
    assert first_below(near) < first_below(far)
    assert near["e"].min() < far["e"].min()


def test_look_ahead_must_be_positive():
    with pytest.raises(ValueError):
        los_heading(1.0, 0.0, 0.0)
