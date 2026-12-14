import math
import numpy as np
import pytest
from ns3d.t02 import D2, E1, POSITIVE_VELOCITY_MODES, fourier_coefficients, spectral_diagnostics, stretching
from ns3d.t02_physical import physical_space_diagnostics

@pytest.mark.parametrize("theta", [0.0, math.pi / 7.0, math.pi / 2.0, math.pi])
def test_fourier_field_is_real_and_divergence_free(theta):
    coefficients = fourier_coefficients(theta)
    assert len(coefficients) == 6
    for k, value in coefficients.items():
        negative = tuple(-component for component in k)
        np.testing.assert_allclose(coefficients[negative], np.conjugate(value), atol=1e-14)
        assert abs(np.dot(np.asarray(k), value)) < 1e-14

def test_base_coefficients_have_the_recorded_mode_norms():
    expected = {(1, 0, 0): 1.0, (0, 1, 1): 2.0, (-1, -1, -1): 6.0}
    for k, velocity in POSITIVE_VELOCITY_MODES.items():
        omega = 1j * np.cross(np.asarray(k, dtype=float), velocity)
        assert np.vdot(omega, omega).real == pytest.approx(expected[k], abs=1e-14)

@pytest.mark.parametrize("theta", [0.0, math.pi / 7.0, math.pi / 2.0, math.pi])
def test_fourier_convolution_gives_fixed_invariants_and_phase_law(theta):
    result = spectral_diagnostics(theta)
    assert result["E1"] == pytest.approx(E1, abs=1e-13)
    assert result["D2"] == pytest.approx(D2, abs=1e-13)
    assert stretching(theta) == pytest.approx(-2.0 * math.sin(theta), abs=1e-13)
    assert result["P_imaginary_residual"] < 1e-13

@pytest.mark.parametrize("theta", [0.0, math.pi / 7.0, math.pi / 2.0, math.pi])
def test_independent_physical_space_quadrature_matches_fourier_sum(theta):
    spectral = spectral_diagnostics(theta)
    physical = physical_space_diagnostics(theta, n=8)
    assert physical["P"] == pytest.approx(spectral["P"], abs=2e-12)
    assert physical["divergence_max"] < 1e-12
    assert physical["velocity_imaginary_max"] < 1e-12
    assert physical["gradient_imaginary_max"] < 1e-12
