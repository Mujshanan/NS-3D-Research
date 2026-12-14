"""Independent physical-space evaluation for NS3D-T02.

Samples the Fourier-defined velocity and derivatives on an N^3 periodic grid,
constructs curl(u) and sym(grad u), then averages omega . S omega. It does not
call the spectral stretching evaluator.
"""
from __future__ import annotations
import numpy as np
from ns3d.t02 import fourier_coefficients

def physical_space_diagnostics(theta: float, n: int = 8) -> dict[str, float]:
    """Evaluate stretching on an n^3 grid and report reality/divergence checks."""
    if n < 4:
        raise ValueError("n must be at least 4 for this cubic Fourier product")
    coefficients = fourier_coefficients(theta)
    coordinates = 2.0 * np.pi * np.arange(n, dtype=float) / n
    x, y, z = np.meshgrid(coordinates, coordinates, coordinates, indexing="ij")
    velocity = np.zeros((n, n, n, 3), dtype=np.complex128)
    gradient = np.zeros((n, n, n, 3, 3), dtype=np.complex128)
    for wavevector, coefficient in coefficients.items():
        phase = np.exp(1j * (
            wavevector[0] * x + wavevector[1] * y + wavevector[2] * z
        ))
        velocity += phase[..., None] * coefficient
        for component in range(3):
            for coordinate in range(3):
                gradient[..., component, coordinate] += (
                    1j * wavevector[coordinate] * coefficient[component] * phase
                )
    omega = np.empty_like(velocity)
    omega[..., 0] = gradient[..., 2, 1] - gradient[..., 1, 2]
    omega[..., 1] = gradient[..., 0, 2] - gradient[..., 2, 0]
    omega[..., 2] = gradient[..., 1, 0] - gradient[..., 0, 1]
    strain = 0.5 * (gradient + np.swapaxes(gradient, -1, -2))
    pointwise_stretching = np.einsum("...i,...ij,...j->...", omega, strain, omega)
    divergence = np.trace(gradient, axis1=-2, axis2=-1)
    return {
        "P": float(pointwise_stretching.mean().real),
        "divergence_max": float(np.max(np.abs(divergence))),
        "velocity_imaginary_max": float(np.max(np.abs(velocity.imag))),
        "gradient_imaginary_max": float(np.max(np.abs(gradient.imag))),
        "grid_size": int(n),
    }
