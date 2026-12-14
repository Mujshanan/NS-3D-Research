"""Independent physical-space stretching evaluator for NS3D-T01."""
from __future__ import annotations

import numpy as np


def physical_stretching(velocity_coefficients, n: int):
    """Sample u and ∇u, form curl(u) and S, then average ω·Sω.

    This calculation does not call the spectral triad partition routine.
    """
    max_component = max(abs(v) for k in velocity_coefficients for v in k)
    if not 3 * max_component < n:
        raise ValueError(
            f"grid N={n} is not alias-safe for cubic products with K={max_component}"
        )
    x = 2.0 * np.pi * np.arange(n, dtype=float) / n
    xx, yy, zz = np.meshgrid(x, x, x, indexing="ij")
    points = (xx, yy, zz)
    u = np.zeros((n, n, n, 3), dtype=np.complex128)
    grad = np.zeros((n, n, n, 3, 3), dtype=np.complex128)
    for k, coeff in velocity_coefficients.items():
        phase = np.exp(1j * sum(k[j] * points[j] for j in range(3)))
        u += phase[..., None] * coeff
        for component in range(3):
            for coordinate in range(3):
                grad[..., component, coordinate] += (
                    1j * k[coordinate] * coeff[component] * phase
                )
    omega = np.empty_like(u)
    omega[..., 0] = grad[..., 2, 1] - grad[..., 1, 2]
    omega[..., 1] = grad[..., 0, 2] - grad[..., 2, 0]
    omega[..., 2] = grad[..., 1, 0] - grad[..., 0, 1]
    strain = 0.5 * (grad + np.swapaxes(grad, -1, -2))
    value = np.einsum("...i,...ij,...j->...", omega, strain, omega)
    divergence = np.trace(grad, axis1=-2, axis2=-1)
    return {
        "P": float(value.mean().real),
        "divergence_max": float(np.max(np.abs(divergence))),
        "velocity_imaginary_max": float(np.max(np.abs(u.imag))),
        "gradient_imaginary_max": float(np.max(np.abs(grad.imag))),
        "grid_size": int(n),
    }
