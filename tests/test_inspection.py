import numpy as np

from auvschool.inspection import (Pipe, critical_length, find_spans, fit_circle, measure_gap, natural_frequency,
                                  pipe_bottom, scan, seabed, viv_screen)


def test_circle_fit_recovers_a_known_circle():
    a = np.linspace(0.2, np.pi - 0.2, 50)          # upper half only, like a laser sees a pipe
    yc, zc, r = fit_circle(0.3 + 0.16 * np.cos(a), 1.2 + 0.16 * np.sin(a))
    assert np.allclose([yc, zc, r], [0.3, 1.2, 0.16], atol=1e-9)


def test_natural_frequency_falls_with_length_squared():
    p = Pipe()
    assert np.isclose(natural_frequency(p, 10.0) / natural_frequency(p, 20.0), 4.0)


def test_critical_length_gives_the_limit_reduced_velocity():
    p = Pipe()
    for U, lim in ((0.5, 1.0), (1.0, 2.0)):
        assert np.isclose(viv_screen(p, critical_length(p, U, lim), U)["V_R"], lim)


def test_laser_measures_the_gap_to_a_few_millimetres():
    p, rng = Pipe(), np.random.default_rng(3)
    for x in (10.0, 40.0, 95.0, 150.0):
        g = measure_gap(*scan(x, p, offset=0.05, rng=rng), p)["gap"]
        assert abs(g - (pipe_bottom(x) - seabed(x))) < 0.005


def test_span_detector_finds_the_three_spans():
    p, rng = Pipe(), np.random.default_rng(1)
    xs = np.arange(0.0, 200.0, 0.25)
    gaps = np.array([measure_gap(*scan(x, p, rng=rng), p)["gap"] for x in xs])
    spans = find_spans(xs, gaps)
    truth = find_spans(xs, pipe_bottom(xs) - seabed(xs))
    assert len(spans) == len(truth) == 3
    for s, t in zip(spans, truth):
        assert abs(s["length"] - t["length"]) <= 0.5
