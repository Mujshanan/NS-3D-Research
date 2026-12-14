import importlib.util
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "experiments" / "NS2D-T03-E18" / "run_experiment.py"
SPEC = importlib.util.spec_from_file_location("ns2d_t03_e18", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


def test_model_mask_and_laminar_state():
    assert MODULE.N == 48
    assert not MODULE.MASK[0, 0]
    negative = np.roll(np.roll(MODULE.MASK[::-1, ::-1], 1, axis=0), 1, axis=1)
    assert np.array_equal(MODULE.MASK, negative)
    residual = MODULE.rhs(MODULE.BASE)
    assert np.max(np.abs(residual)) < 1e-12


def test_random_tails_are_high_mode_and_equalized():
    for m in MODULE.CUTOFFS:
        low = MODULE.K2 <= m * m + 1e-12
        high = MODULE.MASK & (~low)
        a = MODULE.random_tail(1000 + 10 * m, m, 0.01)
        b = MODULE.random_tail(2000 + 10 * m, m, 0.01)
        assert MODULE.omega_l2(a, low) == 0.0
        assert MODULE.omega_l2(b, low) == 0.0
        assert abs(MODULE.omega_l2(a, high) - 0.01) < 1e-12
        assert abs(MODULE.omega_l2(b, high) - 0.01) < 1e-12
        assert MODULE.hermitian_residual(a) < 1e-12
        assert MODULE.hermitian_residual(b) < 1e-12


def test_initial_pair_has_identical_low_modes_and_enstrophy():
    low = MODULE.K2 <= 2**2 + 1e-12
    high = MODULE.MASK & (~low)
    a = MODULE.BASE + MODULE.random_tail(1020, 2, 0.02)
    b = MODULE.BASE + MODULE.random_tail(2020, 2, 0.02)
    assert MODULE.omega_l2(a - b, low) < 1e-14
    assert abs(MODULE.enstrophy(a) - MODULE.enstrophy(b)) < 1e-14
    assert MODULE.omega_l2(a, high) > 0
    assert MODULE.omega_l2(b, high) > 0


def test_spectral_gap_is_positive_for_declared_cutoffs():
    for m in MODULE.CUTOFFS:
        low = MODULE.K2 <= m * m + 1e-12
        high = MODULE.MASK & (~low)
        gap = float(np.min(MODULE.K2[high]) - np.max(MODULE.K2[low]))
        assert gap > 0


def test_integrator_preserves_finite_real_fourier_state():
    z0 = MODULE.BASE + MODULE.random_tail(123, 2, 0.005)
    trajectory = MODULE.integrate(z0, horizon=0.02, step=0.0025)
    assert trajectory.shape[0] == 2
    assert np.isfinite(trajectory).all()
    assert MODULE.hermitian_residual(trajectory[-1]) < 1e-10
    assert abs(trajectory[-1][0, 0]) < 1e-14
