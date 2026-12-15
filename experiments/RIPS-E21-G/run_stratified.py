"""Stratified E21-G phase/density sensitivity audit on a small E21-F subset."""
from __future__ import annotations

import csv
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
NU, SEED, LEVEL = 0.10, 111, 0.10
SIDES = (4, 8, 16)
HORIZON = E21F.E21C.HORIZON


def selected_layouts(side: int) -> list[dict]:
    step = E20.N // side
    offsets = ((0, 0), (step//2, step//2))
    all_layouts = E21F.layouts(side)
    selected = []
    for dx, dy in dict.fromkeys(offsets):
        selected.append(next(
            layout for layout in all_layouts
            if layout["dx"] == dx and layout["dy"] == dy
        ))
    return selected


def evaluate_case(side: int, layout: dict) -> dict:
    a0, b0, meta = E21F.make_phase_pair(NU, SEED, LEVEL, side, layout)
    rowspace, rank = layout_rowspace(layout)
    steps = int(round(HORIZON/E20.DT))
    states_a = primal_trajectory(a0, NU, steps)
    states_b = primal_trajectory(b0, NU, steps)
    delta0 = b0-a0
    _, tangent_delta_T = integrate_tangent(a0, delta0, NU, steps)

    sensors = layout["sensors"]
    m = len(sensors)
    normalization = np.sqrt(m)*meta["base_rms"]
    linear = sensor_jvp(tangent_delta_T, sensors)/normalization
    nonlinear = sensor_jvp(states_b[-1]-states_a[-1], sensors)/normalization
    linear_rms = float(np.linalg.norm(linear))
    nonlinear_rms = float(np.linalg.norm(nonlinear))
    pair_error = abs(linear_rms-nonlinear_rms)/max(nonlinear_rms, 1e-14)

    lanczos_steps = min(m, 32)
    sensitivity = largest_restricted_sensitivity(
        states_a, NU, rowspace, sensors,
        normalization=normalization,
        iterations=lanczos_steps,
        seed=side*10000+layout["dx"]*100+layout["dy"],
        tolerance=1e-7,
    )
    return {
        "pair_id": meta["pair_id"],
        "sensor_side": side,
        "sensor_count": m,
        "phase_dx": layout["dx"],
        "phase_dy": layout["dy"],
        "nu": NU,
        "seed": SEED,
        "perturbation_level": LEVEL,
        "horizon": HORIZON,
        "dt": E20.DT,
        "steps": steps,
        "observation_rank": rank,
        "observation_nullity": int(E21F.E21C.BASIS.shape[0]-rank),
        "initial_sensor_mismatch_normalized": meta["initial_sensor_mismatch_normalized"],
        "initial_full_state_gap_normalized": meta["full_state_gap_normalized"],
        "restricted_sensitivity": sensitivity,
        "linearized_terminal_sensor_rms_normalized": linear_rms,
        "nonlinear_terminal_sensor_rms_normalized": nonlinear_rms,
        "finite_pair_relative_difference": pair_error,
        "normalization": "sqrt(sensor_count) * base_rms",
    }


def run() -> dict:
    rows = []
    for side in SIDES:
        for layout in selected_layouts(side):
            rows.append(evaluate_case(side, layout))
    summaries = {}
    for side in SIDES:
        subset = [row for row in rows if row["sensor_side"] == side]
        summaries[str(side*side)] = {
            "case_count": len(subset),
            "sigma_max_min": min(r["restricted_sensitivity"]["sigma_max"] for r in subset),
            "sigma_max_median": float(np.median([
                r["restricted_sensitivity"]["sigma_max"] for r in subset
            ])),
            "sigma_max_max": max(r["restricted_sensitivity"]["sigma_max"] for r in subset),
            "lanczos_converged_cases": sum(
                r["restricted_sensitivity"]["converged"] for r in subset
            ),
            "max_lanczos_residual": max(
                r["restricted_sensitivity"]["eigen_residual"] for r in subset
            ),
            "max_finite_pair_relative_difference": max(
                r["finite_pair_relative_difference"] for r in subset
            ),
        }
    return {
        "experiment": "RIPS-E21-G-STRATIFIED",
        "classification": "FINITE_DIMENSIONAL_STRATIFIED_SENSITIVITY_SUBSET",
        "design": {
            "sensor_sides": list(SIDES),
            "phases_per_density": 2,
            "phase_rule": "offsets (0,0) and (step//2,step//2), step=N//sensor_side",
            "pair_template": {"nu": NU, "seed": SEED, "perturbation_level": LEVEL},
            "horizon": HORIZON,
            "dt": E20.DT,
            "lanczos_iteration_cap": 32,
            "lanczos_tolerance": 1e-7,
        },
        "case_count": len(rows),
        "rows": rows,
        "summaries_by_sensor_count": summaries,
        "interpretation_boundary": (
            "Six preselected phase/density cases using one fixed viscosity/seed/amplitude "
            "template. Density and phase comparisons are descriptive for this finite sample; "
            "no population law, all-pairs bound, or continuum observability result follows. "
            "Nonconverged Lanczos cases remain approximate and are flagged per row."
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
    path = out/"RIPS-E21-G-stratified.json"
    payload = json.dumps(result, indent=2, sort_keys=True)+"\n"
    path.write_text(payload, encoding="utf-8")
    digest = hashlib.sha256(payload.encode()).hexdigest()
    path.with_suffix(".json.sha256").write_text(
        f"{digest}  {path.name}\n", encoding="utf-8"
    )
    flat_rows = []
    for row in result["rows"]:
        flat = {key: value for key, value in row.items() if key != "restricted_sensitivity"}
        flat.update({
            f"sensitivity_{key}": value
            for key, value in row["restricted_sensitivity"].items()
        })
        flat_rows.append(flat)
    fields = list(dict.fromkeys(k for row in flat_rows for k in row))
    with (out/"RIPS-E21-G-stratified.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(flat_rows)
    print(json.dumps({
        "experiment": result["experiment"],
        "case_count": result["case_count"],
        "summaries_by_sensor_count": result["summaries_by_sensor_count"],
        "sha256": digest,
    }, indent=2))


if __name__ == "__main__":
    main()
