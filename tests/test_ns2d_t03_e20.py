import importlib.util
from pathlib import Path

import numpy as np

SCRIPT = (Path(__file__).resolve().parents[1] / "experiments" /
          "NS2D-T03-E20" / "run_experiment.py")
SPEC = importlib.util.spec_from_file_location("ns2d_t03_e20", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


def test_low_mode_fibers_are_identical_for_all_cutoffs_and_tail_styles():
    for k in MODULE.CUTOFFS:
        for style in ("gaussian", "single_shell", "sparse"):
            a, b = MODULE.initial_pair(k, 1234+k, style)
            assert MODULE.spectral_norm((a-b)*MODULE.low_mask(k)) < 1e-11


def test_strict_dealiasing_excludes_nyquist_boundary():
    assert np.all(~MODULE.DEALIAS | (np.abs(MODULE.KX) < MODULE.N/3))
    assert np.all(~MODULE.DEALIAS | (np.abs(MODULE.KY) < MODULE.N/3))


def test_rhs_is_finite_and_preserves_zero_mean():
    a, _ = MODULE.initial_pair(3, 55)
    out = MODULE.rhs(a, 0.1)
    assert np.isfinite(out).all()
    assert abs(out[0, 0]) < 1e-14


def test_spectral_observables_are_nonnegative():
    a, _ = MODULE.initial_pair(2, 77)
    obs = MODULE.observables(a)
    assert all(np.isfinite(v) and v >= 0 for v in obs.values())


def test_energy_and_enstrophy_spectral_cutoffs_and_high_mode_fractions():
    a, _ = MODULE.initial_pair(2, 77)
    metrics = MODULE.dissipation_proxies(a, 2)
    assert metrics["k99_energy_spectrum"] >= 0
    assert metrics["k99_enstrophy_spectrum"] >= 0
    assert 0 <= metrics["high_mode_energy_fraction"] <= 1 + 1e-12
    assert 0 <= metrics["high_mode_enstrophy_fraction"] <= 1 + 1e-12


def test_configuration_has_predeclared_grid_and_cutoffs():
    assert MODULE.N == 48
    assert MODULE.NU_VALUES == (0.20, 0.10, 0.05, 0.025)
    assert MODULE.HORIZONS == (0.2, 0.4, 0.8, 1.6)
    assert MODULE.CUTOFFS == tuple(range(1, 9))
    assert MODULE.TOLERANCES == (0.05, 0.10, 0.20)
