import numpy as np
import pytest

from ns3d.ckn import ball_offsets, ckn_phase_diagnostics


def test_ball_offsets_are_symmetric_and_inside_periodic_ball():
    offsets = ball_offsets(24, 0.5)
    assert len(offsets) > 0
    assert {tuple(row) for row in offsets} == {
        tuple(-value for value in row) for row in offsets
    }
    dx = 2.0 * np.pi / 24
    assert np.max(np.sum(offsets**2, axis=1) * dx**2) <= 0.5**2 + 1e-14


def test_ckn_constant_velocity_has_analytic_C_and_zero_D():
    n = 12
    times = np.array([0.0, 0.25])
    velocity = np.zeros((2, 3, n, n, n), dtype=np.float64)
    velocity[:, 0] = 1.0
    report = ckn_phase_diagnostics(
        times, velocity, radius=0.5, pressure_centers_per_axis=4
    )
    expected_ball_volume = (
        len(ball_offsets(n, 0.5)) * (2.0 * np.pi / n) ** 3
    )
    assert report["C"]["max"] == pytest.approx(expected_ball_volume, rel=2e-13)
    assert report["C"]["min"] == pytest.approx(expected_ball_volume, rel=2e-13)
    assert report["D"]["max"] < 1e-13
    assert report["D"]["mean_over_sampled_centers"] < 1e-13
    assert report["definition"]["center_maxima_are_sampled"] is True


def test_ckn_rejects_wrong_cylinder_time_length():
    n = 12
    times = np.array([0.0, 0.2])
    velocity = np.zeros((2, 3, n, n, n), dtype=np.float64)
    with pytest.raises(ValueError, match="equal r\^2"):
        ckn_phase_diagnostics(times, velocity, radius=0.5, pressure_centers_per_axis=4)
