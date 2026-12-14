"""NS2D-T04-E01: sparse-observation fibre non-uniqueness experiment.

Construct distinct dealiased vorticity fields that agree at a fixed set of
point sensors, then evolve both under the same forced 2D Galerkin dynamics.
This is a finite-dimensional empirical counterexample-discovery protocol.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
E20_PATH = ROOT / "experiments" / "NS2D-T03-E20" / "run_experiment.py"
SPEC = importlib.util.spec_from_file_location("ns2d_t03_e20", E20_PATH)
E20 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(E20)

N = E20.N
NU_VALUES = (0.10, 0.05)
HORIZON = 0.8
SEEDS = (11, 23, 37)
PERTURBATION_LEVELS = (0.10, 0.20)
SENSOR_X = (1, 13, 25, 37)
SENSOR_Y = (3, 15, 27, 39)
SENSORS = tuple((i, j) for i in SENSOR_X for j in SENSOR_Y)
SENSOR_TOL = 2e-10


def _real_fourier_basis() -> np.ndarray:
    """Return real cos/sin basis fields for all nonzero dealiased modes."""
    x = 2.0 * np.pi * np.arange(N) / N
    y = 2.0 * np.pi * np.arange(N) / N
    xx, yy = np.meshgrid(x, y, indexing="ij")
    fields = []
    for kx in range(-N // 3 + 1, N // 3):
        for ky in range(-N // 3 + 1, N // 3):
            if kx == 0 and ky == 0:
                continue
            if not (kx > 0 or (kx == 0 and ky > 0)):
                continue
            phase = kx * xx + ky * yy
            fields.append(np.cos(phase))
            fields.append(np.sin(phase))
    return np.asarray(fields, dtype=float)


BASIS = _real_fourier_basis()
BASIS_FLAT = BASIS.reshape(BASIS.shape[0], -1)
SENSOR_FLAT = np.asarray([i * N + j for i, j in SENSORS], dtype=int)
SENSOR_MATRIX = BASIS_FLAT[:, SENSOR_FLAT].T
_, SENSOR_SINGULAR_VALUES, SENSOR_VH = np.linalg.svd(
    SENSOR_MATRIX, full_matrices=False
)
SENSOR_RANK = int(np.sum(
    SENSOR_SINGULAR_VALUES > SENSOR_SINGULAR_VALUES[0] * 1e-12
))
SENSOR_ROWSPACE = SENSOR_VH[:SENSOR_RANK]


def sensor_values(z_hat: np.ndarray) -> np.ndarray:
    field = np.fft.ifft2(z_hat).real
    return np.asarray([field[i, j] for i, j in SENSORS], dtype=float)


def _nullspace_perturbation(seed: int, target_rms: float) -> np.ndarray:
    rng = np.random.default_rng(seed)
    coeff = rng.standard_normal(BASIS.shape[0])
    coeff -= SENSOR_ROWSPACE.T @ (SENSOR_ROWSPACE @ coeff)
    field = (coeff @ BASIS_FLAT).reshape(N, N)
    field -= np.mean(field)
    rms = float(np.sqrt(np.mean(field**2)))
    if rms <= 1e-12:
        raise RuntimeError("projected sensor-null perturbation is degenerate")
    field *= target_rms / rms
    residual = np.asarray([field[i, j] for i, j in SENSORS])
    if float(np.max(np.abs(residual))) > SENSOR_TOL * max(target_rms, 1.0):
        raise RuntimeError("sensor-nullspace projection exceeded tolerance")
    return field


def make_pair(
    nu: float, seed: int, perturbation_level: float
) -> tuple[np.ndarray, np.ndarray, dict[str, float]]:
    rng = np.random.default_rng(seed)
    common = np.fft.fft2(rng.standard_normal((N, N))) * E20.low_mask(4)
    y = 2.0 * np.pi * np.arange(N) / N
    laminar = np.fft.fft2(
        -E20.FORCE / nu * np.cos(y)[None, :] * np.ones((N, 1))
    )
    base_hat = E20.DEALIAS * (common + laminar)
    base_hat[E20.ZERO] = 0.0
    base_rms = E20.spectral_norm(base_hat)
    target = perturbation_level * base_rms
    p = _nullspace_perturbation(seed + 100_003, target)
    q = _nullspace_perturbation(seed + 200_003, target)
    a = E20.DEALIAS * (base_hat + np.fft.fft2(p))
    b = E20.DEALIAS * (base_hat + np.fft.fft2(q))
    a[E20.ZERO] = b[E20.ZERO] = 0.0
    initial_sensor_gap = float(np.sqrt(np.mean(
        (sensor_values(a) - sensor_values(b))**2
    )) / max(base_rms, 1e-12))
    initial_state_gap = E20.spectral_norm(a - b) / max(base_rms, 1e-12)
    if initial_sensor_gap > SENSOR_TOL:
        raise RuntimeError(f"initial sensor mismatch: {initial_sensor_gap}")
    return a, b, {
        "base_rms": base_rms,
        "initial_sensor_gap_normalized": initial_sensor_gap,
        "initial_state_gap_normalized": initial_state_gap,
    }


def evaluate_pair(nu: float, seed: int, level: float) -> dict:
    a0, b0, initial = make_pair(nu, seed, level)
    trajectory_a = E20.integrate(a0, nu, HORIZON)
    trajectory_b = E20.integrate(b0, nu, HORIZON)
    enstrophy_scale = max(
        0.5 * (E20.observables(a0)["enstrophy"]
               + E20.observables(b0)["enstrophy"]),
        1e-10,
    )
    state_gaps = []
    sensor_gaps = []
    enstrophy_gaps = []
    times = []
    for (ta, za), (tb, zb) in zip(trajectory_a, trajectory_b):
        if abs(ta - tb) > 1e-12:
            raise RuntimeError("paired trajectories have inconsistent times")
        times.append(float(ta))
        state_gaps.append(
            E20.spectral_norm(za - zb) / max(initial["base_rms"], 1e-12)
        )
        sensor_gaps.append(
            float(np.sqrt(np.mean(
                (sensor_values(za) - sensor_values(zb))**2
            )) / max(initial["base_rms"], 1e-12))
        )
        ea = E20.observables(za)["enstrophy"]
        eb = E20.observables(zb)["enstrophy"]
        enstrophy_gaps.append(abs(ea - eb) / enstrophy_scale)
    return {
        "nu": nu,
        "seed": seed,
        "perturbation_level": level,
        **initial,
        "max_full_state_gap_normalized": max(state_gaps),
        "max_sensor_gap_normalized": max(sensor_gaps),
        "max_relative_enstrophy_gap": max(enstrophy_gaps),
        "final_full_state_gap_normalized": state_gaps[-1],
        "final_sensor_gap_normalized": sensor_gaps[-1],
        "sample_count": len(times),
        "sample_times": times,
        "interpretation": (
            "same initial point-sensor observations; subsequent separation "
            "is measured in the finite-dimensional Galerkin trajectory"
        ),
    }


def run() -> dict:
    rows = [
        evaluate_pair(nu, seed, level)
        for nu in NU_VALUES
        for level in PERTURBATION_LEVELS
        for seed in SEEDS
    ]
    return {
        "experiment": "NS2D-T04-E01",
        "classification": "FINITE_DIMENSIONAL_OBSERVATION_FIBRE_DIAGNOSTIC",
        "model": (
            "forced 2D periodic vorticity Fourier-Galerkin model; N=48; "
            "strict rectangular 2/3 dealiasing; RK4"
        ),
        "observation_operator": (
            "16 point samples of vorticity on the fixed 4x4 sensor array "
            "defined by SENSOR_X and SENSOR_Y"
        ),
        "configuration": {
            "N": N,
            "viscosities": list(NU_VALUES),
            "horizon": HORIZON,
            "seeds": list(SEEDS),
            "perturbation_levels_relative_to_base_rms": list(PERTURBATION_LEVELS),
            "sensor_count": len(SENSORS),
            "sensor_coordinates_grid_indices": [list(p) for p in SENSORS],
            "dealiased_real_basis_dimension": int(BASIS.shape[0]),
            "sensor_matrix_rank": SENSOR_RANK,
            "sensor_nullity": int(BASIS.shape[0] - SENSOR_RANK),
            "dt": E20.DT,
            "sample_every_steps": E20.SAMPLE_EVERY,
            "sensor_match_tolerance": SENSOR_TOL,
        },
        "pair_count": len(rows),
        "rows": rows,
        "claim_boundary": (
            "A finite-dimensional empirical demonstration of distinct initial "
            "states in the same sparse-observation fibre. A sampled future "
            "separation is a counterexample to predictive sufficiency for this "
            "operator, metric, horizon, and tested pair. No all-pairs upper "
            "bound, continuum claim, posterior calibration, or global-attractor "
            "claim is established."
        ),
    }


def main() -> None:
    result = run()
    out = ROOT / "results" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    path = out / "NS2D-T04-E01-observation-fibre.json"
    payload = json.dumps(result, indent=2, sort_keys=True) + "\n"
    path.write_text(payload, encoding="utf-8")
    digest = hashlib.sha256(payload.encode()).hexdigest()
    path.with_suffix(".json.sha256").write_text(
        f"{digest}  {path.name}\n", encoding="utf-8"
    )
    import csv
    csv_path = out / "NS2D-T04-E01-observation-fibre.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        fields = [
            "nu", "seed", "perturbation_level",
            "initial_sensor_gap_normalized", "initial_state_gap_normalized",
            "max_full_state_gap_normalized", "max_sensor_gap_normalized",
            "max_relative_enstrophy_gap", "final_full_state_gap_normalized",
            "final_sensor_gap_normalized", "sample_count",
        ]
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows({k: row[k] for k in fields} for row in result["rows"])
    print(json.dumps({
        "experiment": result["experiment"],
        "pair_count": result["pair_count"],
        "sensor_count": len(SENSORS),
        "sensor_nullity": result["configuration"]["sensor_nullity"],
        "max_initial_sensor_gap": max(
            r["initial_sensor_gap_normalized"] for r in result["rows"]
        ),
        "max_future_sensor_gap": max(
            r["max_sensor_gap_normalized"] for r in result["rows"]
        ),
        "max_future_state_gap": max(
            r["max_full_state_gap_normalized"] for r in result["rows"]
        ),
        "sha256": digest,
        "raw_output": str(path),
    }, indent=2))


if __name__ == "__main__":
    main()
