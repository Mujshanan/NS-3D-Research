"""Finite-grid CKN cylinder diagnostics for periodic Fourier trajectories.

The implementation reports sampled-center diagnostics only. Ball integrals use
periodic voxel-center quadrature; pressure means are recomputed independently
for each center and snapshot. No continuous-center supremum is asserted.
"""
from __future__ import annotations

import numpy as np

from .t05_audit import reconstruct_pressure


def ball_offsets(n: int, radius: float) -> np.ndarray:
    if n < 4 or radius <= 0:
        raise ValueError("n >= 4 and radius > 0 required")
    dx = 2.0 * np.pi / n
    reach = int(np.ceil(radius / dx))
    offsets = []
    for i in range(-reach, reach + 1):
        for j in range(-reach, reach + 1):
            for k in range(-reach, reach + 1):
                if dx * dx * (i*i + j*j + k*k) <= radius * radius:
                    offsets.append((i, j, k))
    return np.asarray(offsets, dtype=np.int64)


def _periodic_ball_sum(field: np.ndarray, offsets: np.ndarray) -> np.ndarray:
    n = field.shape[0]
    kernel = np.zeros((n, n, n), dtype=np.float64)
    for i, j, k in offsets:
        kernel[i % n, j % n, k % n] += 1.0
    return np.fft.ifftn(
        np.fft.fftn(field) * np.fft.fftn(kernel)
    ).real


def _center_lattice(n: int, count_per_axis: int) -> np.ndarray:
    if count_per_axis < 1 or count_per_axis > n:
        raise ValueError("center count must be between 1 and N")
    indices = np.rint(np.linspace(0, n, count_per_axis, endpoint=False)).astype(int) % n
    x, y, z = np.meshgrid(indices, indices, indices, indexing="ij")
    return np.stack((x.ravel(), y.ravel(), z.ravel()), axis=1)


def _local_pressure_deviation_sum(
    pressure: np.ndarray, offsets: np.ndarray, centers: np.ndarray,
    local_means: np.ndarray,
) -> np.ndarray:
    n = pressure.shape[0]
    result = np.zeros(len(centers), dtype=np.float64)
    cx, cy, cz = centers.T
    for oi, oj, ok in offsets:
        values = pressure[(cx + oi) % n, (cy + oj) % n, (cz + ok) % n]
        result += np.abs(values - local_means) ** 1.5
    return result


def ckn_phase_diagnostics(
    times: np.ndarray,
    velocity: np.ndarray,
    radius: float = 0.5,
    pressure_centers_per_axis: int = 16,
) -> dict:
    """Compute C on every grid center and D on a sampled center lattice.

    velocity has shape (nt, 3, N, N, N), and can be a read-only memmap.
    Times must span the full CKN interval [t0-r^2, t0] and be uniform.
    """
    t = np.asarray(times, dtype=np.float64)
    if velocity.ndim != 5 or velocity.shape[0] != len(t) or velocity.shape[1] != 3:
        raise ValueError("velocity must have shape (nt, 3, N, N, N)")
    n = velocity.shape[-1]
    if velocity.shape[-3:] != (n, n, n):
        raise ValueError("velocity grid must be cubic")
    if len(t) < 2 or np.any(np.diff(t) <= 0):
        raise ValueError("times must be strictly increasing with >=2 snapshots")
    dt = np.diff(t)
    if not np.allclose(dt, dt[0], rtol=1e-10, atol=1e-14):
        raise ValueError("uniform saved-time spacing required")
    if not np.isclose(t[-1] - t[0], radius**2, rtol=1e-10, atol=1e-12):
        raise ValueError("saved interval must equal r^2 for the CKN cylinder")

    dx = 2.0 * np.pi / n
    offsets = ball_offsets(n, radius)
    voxel_volume = dx**3
    discrete_ball_volume = len(offsets) * voxel_volume
    analytic_ball_volume = 4.0 * np.pi * radius**3 / 3.0
    centers = _center_lattice(n, pressure_centers_per_axis)
    center_idx = tuple(centers.T)
    c_integrand = np.zeros((n, n, n), dtype=np.float64)
    d_integrand = np.zeros(len(centers), dtype=np.float64)
    audit_max = {
        "div_linf": 0.0,
        "pressure_poisson_linf": 0.0,
        "pressure_mean_abs": 0.0,
        "pressure_imaginary_linf": 0.0,
    }

    freq = np.fft.fftfreq(n, d=1.0 / n)
    kx, ky, kz = np.meshgrid(freq, freq, freq, indexing="ij")
    for it in range(len(t)):
        u = np.asarray(velocity[it], dtype=np.float64)
        speed_cubed = np.sum(u*u, axis=0) ** 1.5
        c_spatial = _periodic_ball_sum(speed_cubed, offsets)

        pressure, pdiag = reconstruct_pressure(u)
        pbar_field = _periodic_ball_sum(pressure, offsets) / len(offsets)
        pbar_centers = pbar_field[center_idx]
        d_spatial = _local_pressure_deviation_sum(
            pressure, offsets, centers, pbar_centers
        )

        uhat = np.fft.fftn(u, axes=(-3, -2, -1))
        div = np.fft.ifftn(
            1j * (kx*uhat[0] + ky*uhat[1] + kz*uhat[2])
        ).real
        audit_max["div_linf"] = max(audit_max["div_linf"], float(np.max(np.abs(div))))
        for key in ("pressure_poisson_linf", "pressure_mean_abs", "pressure_imaginary_linf"):
            audit_max[key] = max(audit_max[key], float(pdiag[key]))

        weight = 0.5 if it in (0, len(t)-1) else 1.0
        c_integrand += weight * c_spatial * voxel_volume
        d_integrand += weight * d_spatial * voxel_volume
        if it % 16 == 0:
            print(f"CKN snapshot {it+1}/{len(t)}", flush=True)

    time_weight = float(dt[0]) / radius**2
    c_values = c_integrand * time_weight
    d_values = d_integrand * time_weight
    flat_c = c_values.ravel()
    c_argmax = int(np.argmax(flat_c))
    c_index = np.unravel_index(c_argmax, c_values.shape)
    d_argmax = int(np.argmax(d_values))
    return {
        "definition": {
            "radius": float(radius),
            "time_interval": [float(t[0]), float(t[-1])],
            "time_snapshots": int(len(t)),
            "saved_dt": float(dt[0]),
            "time_rule": "trapezoidal",
            "space_rule": "periodic voxel-center ball quadrature",
            "voxel_spacing": float(dx),
            "ball_offset_count": int(len(offsets)),
            "discrete_ball_volume": float(discrete_ball_volume),
            "analytic_ball_volume": float(analytic_ball_volume),
            "relative_ball_volume_error": float(
                discrete_ball_volume / analytic_ball_volume - 1.0
            ),
            "pressure_mean": "recomputed independently per center and snapshot",
            "c_center_set": f"all {n}^3 grid centers",
            "d_center_set": f"{pressure_centers_per_axis}^3 periodic lattice centers",
            "center_maxima_are_sampled": True,
        },
        "C": {
            "max": float(flat_c[c_argmax]),
            "mean_over_all_grid_centers": float(np.mean(flat_c)),
            "max_center_index": [int(v) for v in c_index],
            "min": float(np.min(flat_c)),
            "values": c_values.tolist(),
        },
        "D": {
            "max": float(d_values[d_argmax]),
            "mean_over_sampled_centers": float(np.mean(d_values)),
            "max_center_index": [int(v) for v in centers[d_argmax]],
            "min": float(np.min(d_values)),
            "center_indices": centers.tolist(),
            "values": d_values.tolist(),
        },
        "independent_field_audit_maxima": audit_max,
    }
