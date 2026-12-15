"""Finite-grid CKN cylinder diagnostics for periodic Fourier trajectories.

Ball integrals use periodic voxel-center values with subcell-estimated cut-cell
weights. Pressure means are recomputed independently for each center/time.
Reported maxima are sampled-center maxima, never continuous suprema.
"""
from __future__ import annotations

import numpy as np

from .t05_audit import reconstruct_pressure


def ball_weights(n: int, radius: float, subdivisions: int = 12):
    """Return integer voxel offsets and subcell-estimated ball fractions."""
    if n < 4 or radius <= 0 or subdivisions < 2:
        raise ValueError("n >= 4, radius > 0, subdivisions >= 2 required")
    dx = 2.0 * np.pi / n
    reach = int(np.ceil(radius / dx + 0.5))
    sub = (np.arange(subdivisions, dtype=np.float64) + 0.5) / subdivisions - 0.5
    a, b, c = np.meshgrid(sub, sub, sub, indexing="ij")
    subpoints = np.stack((a.ravel(), b.ravel(), c.ravel()), axis=1)
    offsets, weights = [], []
    for i in range(-reach, reach + 1):
        for j in range(-reach, reach + 1):
            for k in range(-reach, reach + 1):
                points = (np.array([i, j, k], dtype=np.float64)[None, :] + subpoints) * dx
                fraction = float(np.mean(np.sum(points * points, axis=1) <= radius * radius))
                if fraction > 0.0:
                    offsets.append((i, j, k))
                    weights.append(fraction)
    return np.asarray(offsets, dtype=np.int64), np.asarray(weights, dtype=np.float64)


def center_indicator_weights(n: int, radius: float):
    """Historical voxel-center inclusion rule: unit weights inside the ball."""
    dx = 2.0 * np.pi / n
    reach = int(np.ceil(radius / dx))
    offsets = []
    for i in range(-reach, reach + 1):
        for j in range(-reach, reach + 1):
            for k in range(-reach, reach + 1):
                if dx * dx * (i*i + j*j + k*k) <= radius * radius:
                    offsets.append((i, j, k))
    return np.asarray(offsets, dtype=np.int64), np.ones(len(offsets), dtype=np.float64)


def ball_offsets(n: int, radius: float) -> np.ndarray:
    """Return all periodic voxel cells intersecting the ball."""
    return ball_weights(n, radius)[0]


def _trapezoid_weights(times: np.ndarray) -> np.ndarray:
    weights = np.zeros(len(times), dtype=np.float64)
    weights[0] = 0.5 * (times[1] - times[0])
    weights[-1] = 0.5 * (times[-1] - times[-2])
    if len(times) > 2:
        weights[1:-1] = 0.5 * (times[2:] - times[:-2])
    return weights


def _periodic_ball_sum(
    field: np.ndarray, offsets: np.ndarray, weights: np.ndarray
) -> np.ndarray:
    n = field.shape[0]
    kernel = np.zeros((n, n, n), dtype=np.float64)
    for (i, j, k), weight in zip(offsets, weights):
        kernel[i % n, j % n, k % n] += weight
    return np.fft.ifftn(
        np.fft.fftn(field) * np.fft.fftn(kernel)
    ).real


def _center_lattice(n: int, count_per_axis: int) -> np.ndarray:
    if count_per_axis < 1 or count_per_axis > n:
        raise ValueError("center count must be between 1 and N")
    indices = (np.arange(count_per_axis, dtype=np.int64) * n) // count_per_axis
    x, y, z = np.meshgrid(indices, indices, indices, indexing="ij")
    return np.stack((x.ravel(), y.ravel(), z.ravel()), axis=1)


def _local_pressure_deviation_sum(
    pressure: np.ndarray, offsets: np.ndarray, weights: np.ndarray,
    centers: np.ndarray, local_means: np.ndarray,
) -> np.ndarray:
    n = pressure.shape[0]
    result = np.zeros(len(centers), dtype=np.float64)
    cx, cy, cz = centers.T
    for (oi, oj, ok), weight in zip(offsets, weights):
        values = pressure[(cx + oi) % n, (cy + oj) % n, (cz + ok) % n]
        result += weight * np.abs(values - local_means) ** 1.5
    return result


def ckn_phase_diagnostics(
    times: np.ndarray,
    velocity: np.ndarray,
    radius: float = 0.5,
    pressure_centers_per_axis: int = 16,
    ball_subdivisions: int = 12,
    ball_rule: str = "cut_cell",
    refine_d_half_width: int = 3,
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
    if ball_rule == "cut_cell":
        offsets, weights = ball_weights(n, radius, ball_subdivisions)
        space_rule = "periodic voxel-center quadrature with subcell-estimated cut-cell weights"
    elif ball_rule == "center_indicator":
        offsets, weights = center_indicator_weights(n, radius)
        space_rule = "periodic voxel-center inclusion indicator"
    else:
        raise ValueError("ball_rule must be 'cut_cell' or 'center_indicator'")
    weight_sum = float(np.sum(weights))
    voxel_volume = dx**3
    discrete_ball_volume = weight_sum * voxel_volume
    analytic_ball_volume = 4.0 * np.pi * radius**3 / 3.0
    centers = _center_lattice(n, pressure_centers_per_axis)
    center_idx = tuple(centers.T)
    c_integrand = np.zeros((n, n, n), dtype=np.float64)
    d_integrand = np.zeros(len(centers), dtype=np.float64)
    fine_time_weights = _trapezoid_weights(t)
    coarse_indices = list(range(0, len(t), 2))
    if coarse_indices[-1] != len(t) - 1:
        coarse_indices.append(len(t) - 1)
    coarse_weights = _trapezoid_weights(t[coarse_indices])
    coarse_weight_by_index = dict(zip(coarse_indices, coarse_weights))
    c_coarse = np.zeros((n, n, n), dtype=np.float64)
    d_coarse = np.zeros(len(centers), dtype=np.float64)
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
        c_spatial = _periodic_ball_sum(speed_cubed, offsets, weights)

        pressure, pdiag = reconstruct_pressure(u)
        pbar_field = _periodic_ball_sum(pressure, offsets, weights) / weight_sum
        pbar_centers = pbar_field[center_idx]
        d_spatial = _local_pressure_deviation_sum(
            pressure, offsets, weights, centers, pbar_centers
        )

        uhat = np.fft.fftn(u, axes=(-3, -2, -1))
        div = np.fft.ifftn(
            1j * (kx*uhat[0] + ky*uhat[1] + kz*uhat[2])
        ).real
        audit_max["div_linf"] = max(audit_max["div_linf"], float(np.max(np.abs(div))))
        for key in ("pressure_poisson_linf", "pressure_mean_abs", "pressure_imaginary_linf"):
            audit_max[key] = max(audit_max[key], float(pdiag[key]))

        c_integrand += fine_time_weights[it] * c_spatial * voxel_volume
        d_integrand += fine_time_weights[it] * d_spatial * voxel_volume
        if it in coarse_weight_by_index:
            coarse_weight = coarse_weight_by_index[it]
            c_coarse += coarse_weight * c_spatial * voxel_volume
            d_coarse += coarse_weight * d_spatial * voxel_volume
        if it % 16 == 0:
            print(f"CKN snapshot {it+1}/{len(t)}", flush=True)

    c_values = c_integrand / radius**2
    d_values = d_integrand / radius**2
    c_coarse_values = c_coarse / radius**2
    d_coarse_values = d_coarse / radius**2
    flat_c = c_values.ravel()
    c_argmax = int(np.argmax(flat_c))
    c_index = np.unravel_index(c_argmax, c_values.shape)
    d_argmax = int(np.argmax(d_values))
    coarse_c_flat = c_coarse_values.ravel()
    coarse_d_max = float(np.max(d_coarse_values))
    coarse_c_max = float(np.max(coarse_c_flat))
    coarse_c_mean = float(np.mean(coarse_c_flat))
    coarse_d_mean = float(np.mean(d_coarse_values))

    # Refine the coarse D maximum on every grid center in a local periodic cube.
    d_coarse_center = centers[d_argmax]
    fine_candidates = np.asarray([
        ((d_coarse_center + np.array([i, j, k])) % n)
        for i in range(-refine_d_half_width, refine_d_half_width + 1)
        for j in range(-refine_d_half_width, refine_d_half_width + 1)
        for k in range(-refine_d_half_width, refine_d_half_width + 1)
    ], dtype=np.int64)
    candidate_tuple = tuple(fine_candidates.T)
    candidate_sum = np.zeros(len(fine_candidates), dtype=np.float64)
    cx, cy, cz = fine_candidates.T
    for it in range(len(t)):
        pressure, _ = reconstruct_pressure(np.asarray(velocity[it], dtype=np.float64))
        local_means = np.zeros(len(fine_candidates), dtype=np.float64)
        for (oi, oj, ok), weight in zip(offsets, weights):
            local_means += weight * pressure[(cx + oi) % n, (cy + oj) % n, (cz + ok) % n]
        local_means /= weight_sum
        d_spatial_local = _local_pressure_deviation_sum(
            pressure, offsets, weights, fine_candidates, local_means
        )
        candidate_sum += fine_time_weights[it] * d_spatial_local * voxel_volume
    d_refined_values = candidate_sum / radius**2
    refined_argmax = int(np.argmax(d_refined_values))
    return {
        "definition": {
            "radius": float(radius),
            "time_interval": [float(t[0]), float(t[-1])],
            "time_snapshots": int(len(t)),
            "saved_dt": float(dt[0]),
            "time_rule": "trapezoidal",
            "space_rule": space_rule,
            "ball_rule": ball_rule,
            "ball_subdivisions_per_axis": int(ball_subdivisions) if ball_rule == "cut_cell" else None,
            "voxel_spacing": float(dx),
            "intersecting_voxel_count": int(len(offsets)),
            "discrete_ball_volume": float(discrete_ball_volume),
            "analytic_ball_volume": float(analytic_ball_volume),
            "relative_ball_volume_error": float(discrete_ball_volume / analytic_ball_volume - 1.0),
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
        "temporal_coarsening": {
            "coarse_snapshot_count": int(len(coarse_indices)),
            "coarse_saved_dt_nominal": float(2.0 * dt[0]),
            "C_max": coarse_c_max,
            "C_mean": coarse_c_mean,
            "D_max": coarse_d_max,
            "D_mean": coarse_d_mean,
            "C_max_relative_change": float((coarse_c_max - float(flat_c[c_argmax])) / max(abs(float(flat_c[c_argmax])), 1e-30)),
            "D_max_relative_change": float((coarse_d_max - float(d_values[d_argmax])) / max(abs(float(d_values[d_argmax])), 1e-30)),
        },
        "D_local_grid_refinement": {
            "method": f"all grid centers within +/-{refine_d_half_width} nodes of the 16^3-lattice maximum",
            "candidate_count": int(len(fine_candidates)),
            "max": float(d_refined_values[refined_argmax]),
            "max_center_index": [int(v) for v in fine_candidates[refined_argmax]],
            "coarse_lattice_max": float(d_values[d_argmax]),
            "relative_increase_over_coarse": float((d_refined_values[refined_argmax] - d_values[d_argmax]) / max(abs(d_values[d_argmax]), 1e-30)),
            "is_continuous_supremum": False,
        },
        "independent_field_audit_maxima": audit_max,
    }
