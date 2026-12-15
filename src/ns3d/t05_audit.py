"""Independent physical-array audits for NS3D-T05.

This module does not import or call the production solver. It accepts archived
float64 velocity snapshots and reconstructs derivatives, pressure, divergence,
and a time-differenced momentum residual from scratch.
"""
from __future__ import annotations

import numpy as np


def _spectral_geometry(n: int):
    freq = np.fft.fftfreq(n, d=1.0 / n)
    kx, ky, kz = np.meshgrid(freq, freq, freq, indexing="ij")
    k2 = kx*kx + ky*ky + kz*kz
    mask = ((np.abs(kx) <= n // 3) &
            (np.abs(ky) <= n // 3) &
            (np.abs(kz) <= n // 3))
    mask[0, 0, 0] = True
    return (kx, ky, kz), k2, mask


def _derivatives(u: np.ndarray, waves):
    n = u.shape[-1]
    uh = np.fft.fftn(u, axes=(-3, -2, -1))
    grad = np.empty((3, 3, n, n, n), dtype=np.float64)
    lap = np.empty_like(u, dtype=np.float64)
    for component in range(3):
        lap[component] = np.fft.ifftn(
            -(waves[0]**2 + waves[1]**2 + waves[2]**2) * uh[component]
        ).real
        for axis in range(3):
            grad[component, axis] = np.fft.ifftn(
                1j * waves[axis] * uh[component]
            ).real
    return uh, grad, lap


def reconstruct_pressure(u: np.ndarray) -> tuple[np.ndarray, dict[str, float]]:
    """Independently solve the dealiased periodic pressure-Poisson equation."""
    field = np.asarray(u, dtype=np.float64)
    if field.ndim != 4 or field.shape[0] != 3 or len(set(field.shape[1:])) != 1:
        raise ValueError("u must have shape (3, N, N, N)")
    n = field.shape[1]
    waves, k2, mask = _spectral_geometry(n)
    _, grad, _ = _derivatives(field, waves)
    source = np.zeros((n, n, n), dtype=np.float64)
    for i in range(3):
        for j in range(3):
            source += grad[j, i] * grad[i, j]
    source_hat = np.fft.fftn(source) * mask
    p_hat = np.zeros_like(source_hat)
    nonzero = k2 != 0
    p_hat[nonzero] = source_hat[nonzero] / k2[nonzero]
    pressure_complex = np.fft.ifftn(p_hat)
    pressure = pressure_complex.real
    lap_p = np.fft.ifftn(-k2 * p_hat).real
    source_projected = np.fft.ifftn(source_hat).real
    residual = lap_p + source_projected
    source_l2 = float(np.sqrt(np.mean(source_projected**2)))
    residual_l2 = float(np.sqrt(np.mean(residual**2)))
    return pressure - pressure.mean(), {
        "pressure_poisson_l2": residual_l2,
        "pressure_poisson_linf": float(np.max(np.abs(residual))),
        "pressure_poisson_relative_l2": residual_l2 / max(source_l2, 1e-30),
        "pressure_mean_abs": abs(float(pressure.mean())),
        "pressure_imaginary_linf": float(np.max(np.abs(pressure_complex.imag))),
    }


def _time_derivative(trajectory: np.ndarray, times: np.ndarray, i: int) -> np.ndarray:
    count = len(times)
    h = times[1] - times[0]
    if i == 0:
        return (-3*trajectory[0] + 4*trajectory[1] - trajectory[2]) / (2*h)
    if i == count - 1:
        return (3*trajectory[-1] - 4*trajectory[-2] + trajectory[-3]) / (2*h)
    return (trajectory[i+1] - trajectory[i-1]) / (2*h)


def audit_trajectory(times, velocity, viscosity: float) -> list[dict[str, float]]:
    """Audit archived snapshots using an independent second-order time derivative.

    velocity may be a NumPy array or memmap with shape (nt, 3, N, N, N).
    Uniformly spaced times and at least three snapshots are required.
    """
    t = np.asarray(times, dtype=np.float64)
    if t.ndim != 1 or len(t) < 3 or np.any(np.diff(t) <= 0):
        raise ValueError("times must be strictly increasing with at least 3 entries")
    spacing = np.diff(t)
    if not np.allclose(spacing, spacing[0], rtol=1e-10, atol=1e-14):
        raise ValueError("audit currently requires uniformly spaced snapshots")
    if viscosity <= 0:
        raise ValueError("viscosity must be positive")
    if velocity.ndim != 5 or velocity.shape[0] != len(t) or velocity.shape[1] != 3:
        raise ValueError("velocity must have shape (nt, 3, N, N, N)")
    n = velocity.shape[-1]
    if velocity.shape[-3:] != (n, n, n):
        raise ValueError("velocity grid must be cubic")
    waves, k2, mask = _spectral_geometry(n)
    results = []
    for index in range(len(t)):
        u = np.asarray(velocity[index], dtype=np.float64)
        _, grad, lap = _derivatives(u, waves)
        div = grad[0, 0] + grad[1, 1] + grad[2, 2]
        pressure, pdiag = reconstruct_pressure(u)
        p_hat = np.fft.fftn(pressure)
        grad_p = np.stack([
            np.fft.ifftn(1j * waves[axis] * p_hat).real
            for axis in range(3)
        ])
        nonlinear = np.stack([
            sum(u[j] * grad[i, j] for j in range(3))
            for i in range(3)
        ])
        nonlinear_hat = np.fft.fftn(nonlinear, axes=(-3, -2, -1))
        nonlinear_hat *= mask[None, ...]
        nonlinear = np.fft.ifftn(
            nonlinear_hat, axes=(-3, -2, -1)
        ).real
        ut = _time_derivative(velocity, t, index)
        residual = ut + nonlinear + grad_p - viscosity * lap
        residual_hat = np.fft.fftn(residual, axes=(-3, -2, -1))
        residual = np.fft.ifftn(
            residual_hat * mask[None, ...], axes=(-3, -2, -1)
        ).real
        term_scale = (
            np.linalg.norm(ut.ravel()) +
            np.linalg.norm(nonlinear.ravel()) +
            np.linalg.norm(grad_p.ravel()) +
            viscosity * np.linalg.norm(lap.ravel())
        ) / np.sqrt(residual.size)
        momentum_l2 = float(np.sqrt(np.mean(residual**2)))
        results.append({
            "time": float(t[index]),
            "div_l2": float(np.sqrt(np.mean(div**2))),
            "div_linf": float(np.max(np.abs(div))),
            **pdiag,
            "momentum_l2": momentum_l2,
            "momentum_linf": float(np.max(np.abs(residual))),
            "momentum_relative_l2": momentum_l2 / max(float(term_scale), 1e-30),
        })
    return results
