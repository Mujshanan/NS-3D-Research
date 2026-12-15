"""Small, reproducible E21-G phase-conditioned tangent/adjoint pilot."""
from __future__ import annotations

import hashlib
import json
import os
import platform
from pathlib import Path

import numpy as np

from tangent import (
    E20, E21F, integrate_tangent, largest_restricted_sensitivity,
    layout_rowspace, primal_trajectory, sensor_jvp,
)

ROOT = Path(__file__).resolve().parents[2]


def run() -> dict:
    nu, seed, level, side = 0.10, 111, 0.10, 4
    layout = E21F.layouts(side)[7]
    a0, b0, meta = E21F.make_phase_pair(nu, seed, level, side, layout)
    rowspace, rank = layout_rowspace(layout)
    steps = int(round(E21F.E21C.HORIZON / E20.DT))
    if abs(steps*E20.DT-E21F.E21C.HORIZON) > 1e-12:
        raise RuntimeError("pilot horizon is not an integer number of RK4 steps")

    states_a = primal_trajectory(a0, nu, steps)
    states_b = primal_trajectory(b0, nu, steps)
    hidden_delta = b0-a0
    _, tangent_delta_T = integrate_tangent(a0, hidden_delta, nu, steps)

    sensors = layout["sensors"]
    normalization = np.sqrt(len(sensors))*meta["base_rms"]
    linear_sensor = sensor_jvp(tangent_delta_T, sensors)/normalization
    nonlinear_sensor = sensor_jvp(states_b[-1]-states_a[-1], sensors)/normalization
    linear_rms = float(np.linalg.norm(linear_sensor)/np.sqrt(len(sensors)))
    nonlinear_rms = float(np.linalg.norm(nonlinear_sensor)/np.sqrt(len(sensors)))
    pair_prediction_error = abs(linear_rms-nonlinear_rms)/max(nonlinear_rms, 1e-14)

    sensitivity = largest_restricted_sensitivity(
        states_a, nu, rowspace, sensors,
        normalization=normalization,
        iterations=len(sensors),
        seed=20261215,
        tolerance=1e-8,
    )
    return {
        "experiment": "RIPS-E21-G",
        "classification": "FINITE_DIMENSIONAL_DISCRETE_TANGENT_ADJOINT_PILOT",
        "model": "E21-F forced periodic 2D vorticity Fourier-Galerkin model",
        "configuration": {
            "N": E20.N,
            "nu": nu,
            "horizon": E21F.E21C.HORIZON,
            "dt": E20.DT,
            "steps": steps,
            "sensor_side": side,
            "sensor_count": len(sensors),
            "phase_dx": layout["dx"],
            "phase_dy": layout["dy"],
            "seed": seed,
            "perturbation_level": level,
            "initial_fibre_tolerance": E21F.INITIAL_TOL,
            "rank_relative_tolerance": E21F.RANK_TOL,
        },
        "pair_metadata": meta,
        "observation_rank": rank,
        "observation_nullity": int(E21F.E21C.BASIS.shape[0]-rank),
        "normalization": "sqrt(sensor_count) * base_rms",
        "restricted_sensitivity": sensitivity,
        "finite_pair_comparison": {
            "initial_sensor_mismatch_normalized": meta["initial_sensor_mismatch_normalized"],
            "initial_full_state_gap_normalized": meta["full_state_gap_normalized"],
            "linearized_terminal_sensor_rms_normalized": linear_rms,
            "nonlinear_terminal_sensor_rms_normalized": nonlinear_rms,
            "relative_rms_difference": pair_prediction_error,
            "note": "One finite-amplitude pair comparison; it is not a uniform nonlinear error bound.",
        },
        "claim_boundary": (
            "One phase, one initial pair, one baseline trajectory, and one finite horizon. "
            "The restricted largest singular value is a local first-order diagnostic for "
            "the declared discrete solver and sensor operator, not an all-pairs or continuum "
            "observability certificate."
        ),
        "provenance": {
            "git_commit": os.environ.get("GITHUB_SHA", "local-unrecorded"),
            "python": platform.python_version(),
            "numpy": np.__version__,
        },
    }


def main() -> None:
    result = run()
    out = ROOT/"results"/"raw"
    out.mkdir(parents=True, exist_ok=True)
    path = out/"RIPS-E21-G-pilot.json"
    payload = json.dumps(result, indent=2, sort_keys=True)+"\\n"
    path.write_text(payload, encoding="utf-8")
    digest = hashlib.sha256(payload.encode()).hexdigest()
    path.with_suffix(".json.sha256").write_text(f"{digest}  {path.name}\\n", encoding="utf-8")
    print(json.dumps({
        "experiment": result["experiment"],
        "restricted_sensitivity": result["restricted_sensitivity"],
        "finite_pair_comparison": result["finite_pair_comparison"],
        "sha256": digest,
    }, indent=2))


if __name__ == "__main__":
    main()
