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
