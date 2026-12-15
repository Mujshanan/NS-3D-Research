"""Expanded E21-G phase audit with explicit perturbation-spectrum diagnostics.

Nine deterministic phase offsets are sampled for each of the 4x4, 8x8,
and 16x16 sensor grids. This is a finite stratified audit, not a random
population sample or a causal phase-effect estimate.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import platform
from pathlib import Path

import numpy as np

import run_stratified as stratified
from tangent import E20, E21F

ROOT = Path(__file__).resolve().parents[2]
SIDES = (4, 8, 16)
PHASE_LEVELS = 3
HIGH_MODE_CUTOFF = E20.N / 6.0  # explicitly the upper radial band |k| >= N/6


def selected_phase_layouts(side: int) -> list[dict]:
    """A 3x3 evenly spread phase lattice over the integer phase cell."""
    step = E20.N // side
    offsets = sorted(set((0, step // 2, step - 1)))
    layouts = E21F.layouts(side)
    by_phase = {(item["dx"], item["dy"]): item for item in layouts}
    selected = [by_phase[(dx, dy)] for dx in offsets for dy in offsets]
    if len(selected) != 9:
        raise RuntimeError(f"expected 9 unique phases for side={side}")
    return selected


def spectrum_metrics(field_hat: np.ndarray, base_rms: float) -> dict:
    """Energy-weighted radial centroid and high-band energy fraction.

    Energy uses |omega_hat|^2 on the actual dealiased Fourier support.
    The high-band cutoff is fixed at radial wavenumber |k| >= N/6.
    """
    energy = np.abs(E20.DEALIAS * field_hat) ** 2
    radius = np.sqrt(E20.K2)
    total = float(np.sum(energy))
    if not np.isfinite(total) or total <= 1e-28:
        raise RuntimeError("degenerate perturbation spectrum")
    centroid = float(np.sum(radius * energy) / total)
    high_fraction = float(np.sum(energy[radius >= HIGH_MODE_CUTOFF]) / total)
    physical = np.fft.ifft2(field_hat).real
    rms = float(np.sqrt(np.mean(physical ** 2)))
    return {
        "rms": rms,
        "rms_over_base": rms / max(base_rms, 1e-30),
        "spectral_centroid_radial_wavenumber": centroid,
        "high_mode_energy_fraction_k_ge_N_over_6": high_fraction,
    }


def evaluate_phase(side: int, layout: dict) -> dict:
    row = stratified.evaluate_case(side, layout)
    a, b, _ = E21F.make_phase_pair(
        stratified.NU, stratified.SEED, stratified.LEVEL, side, layout
    )
    base, base_rms = E21F.make_base(stratified.NU, stratified.SEED)
    perturb_a = E20.DEALIAS * (a - base)
    perturb_b = E20.DEALIAS * (b - base)
    difference = E20.DEALIAS * (b - a)
    row["spectral_diagnostics"] = {
        "definition": (
            "Energy-weighted radial centroid and energy fraction at |k|>=N/6; "
            "Fourier energy is restricted to the solver's 2/3-dealiased support."
        ),
        "high_mode_cutoff_radial_wavenumber": HIGH_MODE_CUTOFF,
        "perturbation_a": spectrum_metrics(perturb_a, base_rms),
        "perturbation_b": spectrum_metrics(perturb_b, base_rms),
        "pair_difference": spectrum_metrics(difference, base_rms),
    }
    return row


def summarize(rows: list[dict]) -> dict:
    summary = {}
    for side in SIDES:
        subset = [r for r in rows if r["sensor_side"] == side]
        sigmas = [r["restricted_sensitivity"]["sigma_max"] for r in subset]
        pair_spectra = [r["spectral_diagnostics"]["pair_difference"] for r in subset]
        summary[str(side * side)] = {
            "case_count": len(subset),
            "phase_count": len({(r["phase_dx"], r["phase_dy"]) for r in subset}),
            "sigma_max": {
                "min": float(np.min(sigmas)),
                "median": float(np.median(sigmas)),
                "max": float(np.max(sigmas)),
            },
            "all_lanczos_converged": all(
                r["restricted_sensitivity"]["converged"] for r in subset
            ),
            "max_initial_sensor_mismatch": max(
                r["initial_sensor_mismatch_normalized"] for r in subset
            ),
            "max_finite_pair_relative_difference": max(
                r["finite_pair_relative_difference"] for r in subset
            ),
            "pair_difference_spectral_centroid_median": float(np.median([
                x["spectral_centroid_radial_wavenumber"] for x in pair_spectra
            ])),
            "pair_difference_high_mode_fraction_median": float(np.median([
                x["high_mode_energy_fraction_k_ge_N_over_6"] for x in pair_spectra
            ])),
            "pair_difference_rms_over_base_median": float(np.median([
                x["rms_over_base"] for x in pair_spectra
            ])),
        }
    return summary


def run() -> dict:
    rows = [
        evaluate_phase(side, layout)
        for side in SIDES
        for layout in selected_phase_layouts(side)
    ]
    if len(rows) != 27:
        raise RuntimeError(f"expected 27 cases, received {len(rows)}")
    if len({r["pair_id"] for r in rows}) != 27:
        raise RuntimeError("phase-conditioned pair IDs are not unique")
    if max(r["initial_sensor_mismatch_normalized"] for r in rows) > E21F.INITIAL_TOL:
        raise RuntimeError("initial observation-fibre mismatch exceeds tolerance")
    return {
        "experiment": "RIPS-E21-G-PHASE-SPECTRAL",
        "classification": "FINITE_DIMENSIONAL_STRATIFIED_PHASE_SPECTRAL_AUDIT",
        "design": {
            "sensor_sides": list(SIDES),
            "phases_per_density": 9,
            "phase_rule": (
                "Cartesian product of offsets {0, floor(step/2), step-1}, "
                "step=N/sensor_side"
            ),
            "pair_template": {
                "nu": stratified.NU,
                "seed": stratified.SEED,
                "perturbation_level": stratified.LEVEL,
            },
            "horizon": stratified.HORIZON,
            "dt": E20.DT,
            "lanczos_iteration_cap": 32,
            "lanczos_tolerance": 1e-7,
            "spectral_energy": "abs(omega_hat)^2 on the 2/3-dealiased support",
            "high_mode_cutoff_radial_wavenumber": HIGH_MODE_CUTOFF,
        },
        "case_count": len(rows),
        "rows": rows,
        "summaries_by_sensor_count": summarize(rows),
        "interpretation_boundary": (
            "Twenty-seven deterministic phase/density cases use one fixed viscosity, "
            "seed, and perturbation amplitude. Each phase has its own independently "
            "constructed pair, so phase comparisons are descriptive and not a causal "
            "comparison of the same state pair. Spectral metrics describe the generated "
            "perturbations; they do not establish a density law or explain sensitivity "
            "causally. No all-pairs, probabilistic, or continuum observability guarantee."
        ),
        "provenance": {
            "git_commit": os.environ.get("GITHUB_SHA", "local-unrecorded"),
            "python": platform.python_version(),
            "numpy": np.__version__,
        },
    }


def main() -> None:
    result = run()
    out = ROOT / "results" / "raw"
    out.mkdir(parents=True, exist_ok=True)
    path = out / "RIPS-E21-G-phase-spectral.json"
    payload = json.dumps(result, indent=2, sort_keys=True) + "\n"
    path.write_text(payload, encoding="utf-8")
    digest = hashlib.sha256(payload.encode()).hexdigest()
    path.with_suffix(".json.sha256").write_text(
        f"{digest}  {path.name}\n", encoding="utf-8"
    )
    flat_rows = []
    for row in result["rows"]:
        flat = {k: v for k, v in row.items()
                if k not in {"restricted_sensitivity", "spectral_diagnostics"}}
        flat.update({f"sensitivity_{k}:": v
                     for k, v in row["restricted_sensitivity"].items()})
        for group, values in row["spectral_diagnostics"].items():
            if isinstance(values, dict):
                flat.update({f"spectrum_{group}_{k}": v for k, v in values.items()})
            else:
                flat[f"spectrum_{group}"] = values
        flat_rows.append(flat)
    fields = list(dict.fromkeys(k for row in flat_rows for k in row))
    with (out / "RIPS-E21-G-phase-spectral.csv").open(
        "w", newline="", encoding="utf-8"
    ) as stream:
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
