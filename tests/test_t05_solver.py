import math
import numpy as np
import pytest

from ns3d.t05_solver import T05Config, T05Solver, initial_condition_metadata


@pytest.mark.parametrize("theta, expected_moment", [(0.0, 1.5), (math.pi / 2, 0.0), (math.pi, -1.5)])
def test_initial_phase_fibre_invariants(theta, expected_moment):
    solver = T05Solver(T05Config(n=12), theta)
    values = solver.invariants()
    assert values["energy"] == pytest.approx(7.75, abs=2e-13)
    assert values["enstrophy"] == pytest.approx(8.125, abs=2e-13)
    assert values["cubic_moment"] == pytest.approx(expected_moment, abs=2e-13)
    assert solver.divergence_norms()["div_linf"] < 1e-13


def test_translation_gauge_changes_alpha_not_quotient_observables():
    theta = 0.37
    first = T05Solver(T05Config(n=12), theta, alpha=0.0, beta=0.0)
    shifted = T05Solver(T05Config(n=12), theta, alpha=0.41, beta=-0.23)
    assert first.invariants() == pytest.approx(shifted.invariants(), abs=2e-13)
    assert first.divergence_norms()["div_linf"] < 1e-13
    assert shifted.divergence_norms()["div_linf"] < 1e-13


def test_pressure_reconstruction_satisfies_periodic_poisson_equation():
    solver = T05Solver(T05Config(n=12), 0.31)
    p = solver.pressure_from_velocity()
    grad = solver._physical_gradient(solver.u_hat)
    source = sum(grad[j, i] * grad[i, j]
                 for i in range(3) for j in range(3))
    laplacian_p = np.fft.ifftn(
        -solver.k2 * np.fft.fftn(p)
    ).real
    projected_source = np.fft.ifftn(
        np.fft.fftn(source) * solver.mask
    ).real
    assert np.max(np.abs(laplacian_p + projected_source)) < 2e-12
    assert abs(float(p.mean())) < 1e-14


def test_short_rk4_run_preserves_spectral_divergence_constraint():
    solver = T05Solver(
        T05Config(n=12, viscosity=0.1, dt=0.001, final_time=0.003, save_every=1),
        math.pi / 2,
    )
    records = solver.run()
    assert len(records) == 4
    assert records[-1]["time"] == pytest.approx(0.003)
    assert max(item["div_linf"] for item in records) < 1e-12
    assert all(np.isfinite(item["energy"]) for item in records)


def test_config_rejects_nonintegral_step_count():
    with pytest.raises(ValueError, match="integer multiple"):
        T05Config(n=12, dt=0.003, final_time=0.01).validate()


def test_analytic_metadata_matches_solver_initial_state():
    meta = initial_condition_metadata(math.pi / 3)
    solver = T05Solver(T05Config(n=12), math.pi / 3)
    assert solver.invariants()["energy"] == pytest.approx(meta["energy"], abs=2e-13)
    assert solver.invariants()["enstrophy"] == pytest.approx(meta["enstrophy"], abs=2e-13)
    assert solver.invariants()["cubic_moment"] == pytest.approx(meta["cubic_moment"], abs=2e-13)


from ns3d.t05_audit import audit_trajectory, reconstruct_pressure


def test_independent_pressure_audit_recovers_manufactured_periodic_pressure():
    n = 12
    x = 2.0 * np.pi * np.arange(n) / n
    X, Y, _ = np.meshgrid(x, x, x, indexing="ij")
    u = np.zeros((3, n, n, n), dtype=np.float64)
    u[0] = np.sin(Y)
    u[1] = np.sin(X)
    pressure, diagnostics = reconstruct_pressure(u)
    expected = np.cos(X) * np.cos(Y)
    np.testing.assert_allclose(pressure, expected, atol=2e-13)
    assert diagnostics["pressure_poisson_linf"] < 2e-12
    assert diagnostics["pressure_mean_abs"] < 1e-14


def test_independent_trajectory_audit_on_exact_decaying_shear():
    n = 12
    times = np.linspace(0.0, 0.02, 5)
    x = 2.0 * np.pi * np.arange(n) / n
    _, _, Z = np.meshgrid(x, x, x, indexing="ij")
    trajectory = np.zeros((len(times), 3, n, n, n), dtype=np.float64)
    for index, time in enumerate(times):
        trajectory[index, 0] = np.exp(-0.1 * time) * np.cos(Z)
    report = audit_trajectory(times, trajectory, viscosity=0.1)
    assert max(row["div_linf"] for row in report) < 1e-13
    assert max(row["pressure_poisson_linf"] for row in report) < 1e-13
    assert max(row["momentum_relative_l2"] for row in report) < 1e-6


def test_independent_audit_rejects_nonuniform_snapshot_times():
    trajectory = np.zeros((3, 3, 12, 12, 12), dtype=np.float64)
    with pytest.raises(ValueError, match="uniformly spaced"):
        audit_trajectory([0.0, 0.1, 0.25], trajectory, viscosity=0.1)


def test_phase_pair_has_identical_initial_fourier_magnitudes():
    theta_zero = T05Solver(T05Config(n=12), 0.0)
    theta_quarter = T05Solver(T05Config(n=12), math.pi / 2.0)
    np.testing.assert_allclose(
        np.abs(theta_zero.u_hat), np.abs(theta_quarter.u_hat), atol=2e-13
    )
    assert theta_zero.invariants()["energy"] == pytest.approx(
        theta_quarter.invariants()["energy"], abs=2e-13
    )
    assert theta_zero.invariants()["enstrophy"] == pytest.approx(
        theta_quarter.invariants()["enstrophy"], abs=2e-13
    )


def test_half_step_configuration_preserves_baseline_snapshot_times():
    baseline = T05Config(n=12, dt=0.0005, final_time=0.25, save_every=4)
    half = T05Config(n=12, dt=0.00025, final_time=0.25, save_every=8)
    baseline.validate()
    half.validate()
    base_steps = round(baseline.final_time / baseline.dt)
    half_steps = round(half.final_time / half.dt)
    base_saved = np.arange(0, base_steps + 1, baseline.save_every) * baseline.dt
    half_saved = np.arange(0, half_steps + 1, half.save_every) * half.dt
    np.testing.assert_array_equal(base_saved, half_saved)
    assert len(base_saved) == 126
