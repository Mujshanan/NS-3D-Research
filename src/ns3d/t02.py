"""Constructive Fourier realization of the NS3D-T02 counterexample.

Convention: u(x) = sum_{k in K} U_k exp(i k.x), with spatial averages
normalized over the 2π-periodic cube. Negative modes are Hermitian conjugates.
This is a new explicit realization matching the historical invariants and
phase law; it is not asserted to recover the old script's coefficient format.
"""
from __future__ import annotations
import itertools
import math
import numpy as np

E1 = 9.0
D2 = 46.0

POSITIVE_VELOCITY_MODES = {
    (1, 0, 0): np.array([0.0, 1.0, 0.0], dtype=np.complex128),
    (0, 1, 1): np.array([1.0, 0.0, 0.0], dtype=np.complex128),
    (-1, -1, -1): np.array([1.0, -1.0, 0.0], dtype=np.complex128),
}

def fourier_coefficients(theta: float) -> dict[tuple[int, int, int], np.ndarray]:
    """Return six velocity coefficients, including Hermitian negative modes."""
    coefficients = {}
    for wavevector, base in POSITIVE_VELOCITY_MODES.items():
        value = base.copy()
        if wavevector == (1, 0, 0):
            value *= np.exp(1j * theta)
        coefficients[wavevector] = value
        coefficients[tuple(-component for component in wavevector)] = np.conjugate(value)
    return coefficients

def spectral_diagnostics(theta: float) -> dict[str, float]:
    """Compute E1, D2 and P directly from Fourier convolution sums."""
    velocity = fourier_coefficients(theta)
    vorticity = {
        k: 1j * np.cross(np.asarray(k, dtype=float), value)
        for k, value in velocity.items()
    }
    strain = {
        k: 0.5j * (
            np.outer(np.asarray(k, dtype=float), value)
            + np.outer(value, np.asarray(k, dtype=float))
        )
        for k, value in velocity.items()
    }
    enstrophy = 0.5 * sum(float(np.vdot(value, value).real) for value in vorticity.values())
    palinstrophy = sum(
        float(np.dot(k, k)) * float(np.vdot(vorticity[k], vorticity[k]).real)
        for k in vorticity
    )
    stretching = 0.0j
    wavevectors = tuple(velocity)
    for k, p, q in itertools.product(wavevectors, repeat=3):
        if tuple(k[i] + p[i] + q[i] for i in range(3)) == (0, 0, 0):
            stretching += np.dot(vorticity[k], strain[p] @ vorticity[q])
    return {
        "E1": enstrophy,
        "D2": palinstrophy,
        "P": float(stretching.real),
        "P_imaginary_residual": float(abs(stretching.imag)),
    }

def stretching(theta: float) -> float:
    """Compatibility helper; evaluates the Fourier sum, not a stored phase law."""
    return spectral_diagnostics(theta)["P"]

def phase_table() -> list[dict[str, float]]:
    """Evaluate canonical phases from the coefficient-level calculation."""
    phases = (0.0, math.pi / 2.0, math.pi)
    return [{"theta": theta, **spectral_diagnostics(theta)} for theta in phases]
