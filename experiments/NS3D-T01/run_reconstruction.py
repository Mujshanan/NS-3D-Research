"""Run the new NS3D-T01 finite-matrix reconstruction and hash its evidence."""
from __future__ import annotations

import hashlib
import json
import platform
from pathlib import Path

import numpy as np

from ns3d.t01 import deterministic_field, spectral_diagnostics
from ns3d.t01_physical import physical_stretching

ROOT = Path(__file__).resolve().parents[2]
SOURCE_PATHS = [
    "experiments/NS3D-T01/run_reconstruction.py",
    "src/ns3d/t01.py",
    "src/ns3d/t01_physical.py",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    records = []
    for seed in (17, 29):
        field = deterministic_field(seed)
        for cutoff in (1.5, 2.5, 3.5):
            spectral = spectral_diagnostics(field, cutoff)
            for n in (8, 10, 12):
                physical = physical_stretching(field, n)
                records.append({
                    "seed": seed,
                    "cutoff": cutoff,
                    "grid_size": n,
                    "spectral": spectral,
                    "physical": physical,
                    "absolute_discrepancy": abs(spectral["P"] - physical["P"]),
                })
    payload = {
        "experiment": "NS3D-T01",
        "classification": "NEW_RESULT",
        "historical_artifacts_recovered": False,
        "field_definition": {
            "support": "all nonzero integer wavevectors in [-2,2]^3",
            "coefficient_rule": "seeded complex Gaussian projected onto k-perp, normalized",
            "negative_modes": "Hermitian conjugates",
            "cutoff_rule": "L iff Euclidean wavevector norm < cutoff",
            "ordered_slots": ["vorticity_k", "strain_p", "vorticity_q"],
        },
        "configuration": {
            "seeds": [17, 29],
            "cutoffs": [1.5, 2.5, 3.5],
            "grid_sizes": [8, 10, 12],
            "case_count": len(records),
        },
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "platform": platform.platform(),
        },
        "source_sha256": {p: sha256(ROOT / p) for p in SOURCE_PATHS},
        "records": records,
        "summary": {
            "max_spectral_physical_discrepancy": max(r["absolute_discrepancy"] for r in records),
            "max_divergence_residual": max(r["physical"]["divergence_max"] for r in records),
            "max_velocity_imaginary_residual": max(r["physical"]["velocity_imaginary_max"] for r in records),
            "max_gradient_imaginary_residual": max(r["physical"]["gradient_imaginary_max"] for r in records),
            "max_partition_sum_residual": max(r["spectral"]["partition_sum_residual"] for r in records),
        },
    }
    output = ROOT / "results/raw/NS3D-T01-reconstruction.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    digest = sha256(output)
    (output.with_suffix(output.suffix + ".sha256")).write_text(f"{digest}  {output.name}\n")
    print(json.dumps(payload["summary"], indent=2, sort_keys=True))
    print(f"raw_sha256={digest}")


if __name__ == "__main__":
    main()
