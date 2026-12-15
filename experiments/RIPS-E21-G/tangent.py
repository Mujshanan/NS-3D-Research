"""E21-G discrete tangent-linear diagnostics for the E21-F Fourier-Galerkin model.

This first implementation stage differentiates the *actual RK4 time-discrete
map*. The adjoint stage is intentionally separate and will not be claimed
until its transpose identity is independently tested.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
F_PATH = ROOT / "experiments" / "RIPS-E21-F" / "run_experiment.py"
SPEC = importlib.util.spec_from_file_location("rips_e21g_e21f", F_PATH)
E21F = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(E21F)
E20 = E21F.E20


def tangent_rhs(z: np.ndarray, dz: np.ndarray, nu: float) -> np.ndarray:
    """Exact directional derivative of E20.rhs at z in direction dz."""
    ux, uy = E20.velocity_hat(z)
    dux, duy = E20.velocity_hat(dz)

    ux_phys = np.fft.ifft2(ux).real
    uy_phys = np.fft.ifft2(uy).real
    dux_phys = np.fft.ifft2(dux).real
    duy_phys = np.fft.ifft2(duy).real

    ox = np.fft.ifft2(1j * E20.KX * z).real
    oy = np.fft.ifft2(1j * E20.KY * z).real
    dox = np.fft.ifft2(1j * E20.KX * dz).real
    doy = np.fft.ifft2(1j * E20.KY * dz).real

    dadv = np.fft.fft2(
        dux_phys * ox + ux_phys * dox
        + duy_phys * oy + uy_phys * doy
    )
    out = E20.DEALIAS * (-dadv - nu * E20.K2 * dz)
    out[E20.ZERO] = 0.0
    return out


def tangent_rk4_step(z: np.ndarray, dz: np.ndarray, nu: float) -> tuple[np.ndarray, np.ndarray]:
    """Advance state and its tangent with the same discrete RK4 stages."""
    h = E20.DT
    k1 = E20.rhs(z, nu)
    l1 = tangent_rhs(z, dz, nu)

    z2, d2 = z + 0.5*h*k1, dz + 0.5*h*l1
    k2 = E20.rhs(z2, nu)
    l2 = tangent_rhs(z2, d2, nu)

    z3, d3 = z + 0.5*h*k2, dz + 0.5*h*l2
    k3 = E20.rhs(z3, nu)
    l3 = tangent_rhs(z3, d3, nu)

    z4, d4 = z + h*k3, dz + h*l3
    k4 = E20.rhs(z4, nu)
    l4 = tangent_rhs(z4, d4, nu)

    z_next = z + (h/6.0) * (k1 + 2*k2 + 2*k3 + k4)
    dz_next = dz + (h/6.0) * (l1 + 2*l2 + 2*l3 + l4)
    z_next[E20.ZERO] = 0.0
    dz_next[E20.ZERO] = 0.0
    return E20.DEALIAS * z_next, E20.DEALIAS * dz_next


def integrate_tangent(
    z0: np.ndarray, dz0: np.ndarray, nu: float, steps: int
) -> tuple[np.ndarray, np.ndarray]:
    """Integrate the baseline and tangent for an integer number of RK4 steps."""
    if steps < 0:
        raise ValueError("steps must be nonnegative")
    z, dz = z0.copy(), dz0.copy()
    for _ in range(steps):
        z, dz = tangent_rk4_step(z, dz, nu)
    return z, dz


def central_difference_jvp(
    z0: np.ndarray, direction: np.ndarray, nu: float, steps: int, epsilon: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compare tangent output with a central finite difference of the RK4 map."""
    if epsilon <= 0:
        raise ValueError("epsilon must be positive")
    _, tangent = integrate_tangent(z0, direction, nu, steps)
    plus, _ = integrate_tangent(z0 + epsilon*direction, np.zeros_like(direction), nu, steps)
    minus, _ = integrate_tangent(z0 - epsilon*direction, np.zeros_like(direction), nu, steps)
    fd = (plus - minus) / (2.0*epsilon)
    scale = max(E20.spectral_norm(fd), E20.spectral_norm(tangent), 1e-14)
    relative_error = E20.spectral_norm(fd - tangent) / scale
    return tangent, fd, float(relative_error)


def sensor_jvp(
    dz: np.ndarray, sensors: tuple[tuple[int, int], ...]
) -> np.ndarray:
    """Linearized sensor readings for a real-space vorticity perturbation."""
    return E21F.E21C.sample_field(np.fft.ifft2(dz).real, sensors)
