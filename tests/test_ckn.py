import numpy as np
import pytest

from ns3d.ckn import ball_offsets, ball_weights, center_indicator_weights, ckn_phase_diagnostics


def test_ball_offsets_are_symmetric_and_include_only_intersecting_cells():
    offsets = ball_offsets(24, 0.5)
    assert len(offsets) > 0
    assert {tuple(row) for row in offsets} == {
        tuple(-value for value in row) for row in offsets
    }


def test_subcell_ball_volume_is_close_to_analytic_volume():
    n, radius = 48, 0.5
    offsets, weights = ball_weights(n, radius, subdivisions=12)
    dx = 2.0 * np.pi / n
    discrete_volume = float(np.sum(weights) * dx**3)
    analytic_volume = 4.0 * np.pi * radius**3 / 3.0
    assert len(offsets) == len(weights)
    assert np.all((weights > 0.0) & (weights <= 1.0))
    assert abs(discrete_volume / analytic_volume - 1.0) < 2e-4


def test_ckn_constant_velocity_has_analytic_C_and_zero_D():
    n = 12
    times = np.array([0.0, 0.25])
    velocity = np.zeros((2, 3, n, n, n), dtype=np.float64)
    velocity[:, 0] = 1.0
    report = ckn_phase_diagnostics(
        times, velocity, radius=0.5, pressure_centers_per_axis=4
    )
    offsets, weights = ball_weights(n, 0.5, subdivisions=12)
    expected_ball_volume = float(np.sum(weights) * (2.0 * np.pi / n) ** 3)
    assert report["C"]["max"] == pytest.approx(expected_ball_volume, rel=2e-13)
    assert report["C"]["min"] == pytest.approx(expected_ball_volume, rel=2e-13)
    assert report["D"]["max"] < 1e-13
    assert report["D"]["mean_over_sampled_centers"] < 1e-13
    assert report["definition"]["center_maxima_are_sampled"] is True
    assert report["temporal_coarsening"]["C_max_relative_change"] == pytest.approx(0.0, abs=1e-13)
    assert report["temporal_coarsening"]["D_max_relative_change"] == pytest.approx(0.0, abs=1e-13)
    assert report["D_local_grid_refinement"]["max"] == pytest.approx(0.0, abs=1e-13)


def test_ckn_rejects_wrong_cylinder_time_length():
    n = 12
    times = np.array([0.0, 0.2])
    velocity = np.zeros((2, 3, n, n, n), dtype=np.float64)
    with pytest.raises(ValueError, match="equal r\\^2"):
        ckn_phase_diagnostics(times, velocity, radius=0.5, pressure_centers_per_axis=4)



def test_center_indicator_rule_retains_historical_voxel_count():
    offsets, weights = center_indicator_weights(48, 0.5)
    assert len(offsets) == 251
    assert np.all(weights == 1.0)
    dx = 2.0 * np.pi / 48
    volume = float(np.sum(weights) * dx**3)
    analytic = 4.0 * np.pi * 0.5**3 / 3.0
    assert volume / analytic - 1.0 == pytest.approx(0.0752042989, abs=1e-9)


def test_local_D_grid_refinement_contains_the_coarse_lattice_maximum():
    from ns3d.t05_solver import T05Config, T05Solver

    solver = T05Solver(T05Config(n=12), theta=0.0)
    snapshot = solver.physical_velocity()
    trajectory = np.stack([snapshot, snapshot])
    report = ckn_phase_diagnostics(
        np.array([0.0, 0.25]), trajectory,
        radius=0.5, pressure_centers_per_axis=4
    )
    refined = report["D_local_grid_refinement"]
    assert refined["candidate_count"] == 343
    assert refined["max"] >= refined["coarse_lattice_max"] - 1e-12
    assert refined["is_continuous_supremum"] is False


def test_n64_cut_cell_subdivision_preflight_meets_ball_volume_tolerance():
    offsets, weights = ball_weights(64, 0.5, subdivisions=16)
    dx = 2.0 * np.pi / 64
    discrete = float(np.sum(weights) * dx**3)
    analytic = 4.0 * np.pi * 0.5**3 / 3.0
    assert len(offsets) == 823
    assert abs(discrete / analytic - 1.0) < 2e-4
