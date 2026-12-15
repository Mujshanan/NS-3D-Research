"""Run a tiny end-to-end NS3D-T05 solver/audit smoke test.

This is an integration check only (N=12, short horizon), not the requested
N=48 reconstruction or a reproduction of historical research-session data.
"""
from __future__ import annotations

import hashlib
import json
import platform
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from ns3d.t05_solver import T05Config, T05Solver
from ns3d.t05_audit import audit_trajectory, reconstruct_pressure


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    config = {
        "n": 12,
        "viscosity": 0.1,
        "dt": 0.001,
        "final_time": 0.004,
        "save_every": 1,
        "theta_values": [0.0, float(np.pi / 2.0)],
        "precision": "float64 physical snapshots / complex128 Fourier state",
        "purpose": "integration smoke test only; not N=48 reproduction",
    }
    cfg = T05Config(
        n=config["n"], viscosity=config["viscosity"], dt=config["dt"],
        final_time=config["final_time"], save_every=config["save_every"]
    )
    outdir = ROOT / "results" / "raw" / "NS3D-T05-smoke"
    outdir.mkdir(parents=True, exist_ok=True)
    config_bytes = json.dumps(config, sort_keys=True, separators=(",", ":")).encode()
    results = {
        "study": "NS3D-T05-new-reconstruction-smoke",
        "status": "SMOKE_TEST_ONLY_NOT_PRODUCTION_REPRODUCTION",
        "configuration": config,
        "configuration_sha256": hashlib.sha256(config_bytes).hexdigest(),
        "environment": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "platform": platform.platform(),
        },
        "source_sha256": {
            "solver": sha256(ROOT / "src" / "ns3d" / "t05_solver.py"),
            "audit": sha256(ROOT / "src" / "ns3d" / "t05_audit.py"),
            "runner": sha256(Path(__file__)),
        },
        "phases": {},
    }
    times = np.arange(
        round(cfg.final_time / cfg.dt) + 1, dtype=np.float64
    ) * cfg.dt
    for theta in config["theta_values"]:
        solver = T05Solver(cfg, theta)
        trajectory = np.empty(
            (len(times), 3, cfg.n, cfg.n, cfg.n), dtype=np.float64
        )
        invariants = []
        pressure_comparison = []
        for index, time in enumerate(times):
            if index:
                solver.step()
            trajectory[index] = solver.physical_velocity()
            p_solver = solver.pressure_from_velocity()
            p_audit, _ = reconstruct_pressure(trajectory[index])
            pressure_comparison.append({
                "time": float(time),
                "relative_l2": float(
                    np.linalg.norm((p_solver - p_audit).ravel()) /
                    max(np.linalg.norm(p_audit.ravel()), 1e-30)
                ),
                "absolute_linf": float(np.max(np.abs(p_solver - p_audit))),
            })
            invariants.append({
                "time": float(time),
                **solver.invariants(),
                **solver.divergence_norms(),
            })
        audit = audit_trajectory(times, trajectory, cfg.viscosity)
        phase_label = "theta-0" if abs(theta) < 1e-14 else "theta-pi-over-2"
        array_path = outdir / f"{phase_label}-velocity.npy"
        np.save(array_path, trajectory, allow_pickle=False)
        results["phases"][phase_label] = {
            "theta": float(theta),
            "velocity_file": array_path.name,
            "velocity_sha256": sha256(array_path),
            "invariant_history": invariants,
            "solver_vs_independent_pressure": pressure_comparison,
            "independent_audit": audit,
        }
    report_path = outdir / "smoke-report.json"
    report_path.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    report_hash = sha256(report_path)
    (outdir / "smoke-report.json.sha256").write_text(
        f"{report_hash}  {report_path.name}\n"
    )
    for label, phase in results["phases"].items():
        max_div = max(row["div_linf"] for row in phase["independent_audit"])
        max_p = max(row["pressure_poisson_linf"] for row in phase["independent_audit"])
        max_m = max(row["momentum_relative_l2"] for row in phase["independent_audit"])
        max_pressure_gap = max(
            row["relative_l2"] for row in phase["solver_vs_independent_pressure"]
        )
        print(f"{label}: max_div_linf={max_div:.6e}, "
              f"max_pressure_poisson_linf={max_p:.6e}, "
              f"max_momentum_relative_l2={max_m:.6e}, "
              f"max_pressure_relative_gap={max_pressure_gap:.6e}")
    print(f"report_sha256={report_hash}")


if __name__ == "__main__":
    main()
