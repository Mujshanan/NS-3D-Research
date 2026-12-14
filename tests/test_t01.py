import numpy as np
import pytest

from ns3d.t01 import GROUPS, aliasing_safe, deterministic_field, spectral_diagnostics
from ns3d.t01_physical import physical_stretching


@pytest.mark.parametrize("seed", [17, 29])
def test_generated_field_is_hermitian_and_solenoidal(seed):
    field = deterministic_field(seed)
    assert len(field) == 124
    for k, value in field.items():
        negative = tuple(-v for v in k)
        np.testing.assert_allclose(field[negative], np.conjugate(value), atol=1e-14)
        assert abs(np.dot(np.asarray(k), value)) < 1e-13


@pytest.mark.parametrize("cutoff", [1.5, 2.5, 3.5])
@pytest.mark.parametrize("seed", [17, 29])
def test_eight_way_partition_is_complete(seed, cutoff):
    field = deterministic_field(seed)
    result = spectral_diagnostics(field, cutoff)
    assert tuple(result["partition"]) == GROUPS
    assert sum(result["partition"].values()) == pytest.approx(result["P"], abs=1e-11)
    assert result["P_imaginary_residual"] < 1e-10


@pytest.mark.parametrize("n", [8, 10, 12])
@pytest.mark.parametrize("seed", [17, 29])
def test_independent_physical_space_stretching(seed, n):
    field = deterministic_field(seed)
    spectral = spectral_diagnostics(field, 2.5)
    physical = physical_stretching(field, n)
    assert physical["P"] == pytest.approx(spectral["P"], abs=2e-9)
    assert physical["divergence_max"] < 1e-11
    assert physical["velocity_imaginary_max"] < 1e-11
    assert physical["gradient_imaginary_max"] < 1e-11


def test_aliasing_and_nyquist_boundary_is_fail_closed():
    assert aliasing_safe(8, 2)
    assert aliasing_safe(10, 2)
    assert aliasing_safe(12, 2)
    assert not aliasing_safe(6, 2)
    with pytest.raises(ValueError, match="not alias-safe"):
        physical_stretching(deterministic_field(17), 6)
