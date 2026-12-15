"""Memory-bounded sequential phase-pair runner for the new NS3D-T05 solver.

N=48 is the intended production setting. N=12 is allowed only for a local
integration test. This runner is a new reconstruction, not historical recovery.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import platform
from pathlib import Path
import shutil
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from ns3d.t05_solver import T05Config, T05Solver
from ns3d.t05_audit import audit_trajectory, reconstruct_pressure
from ns3d.ckn import ckn_phase_diagnostics


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def run_phase_pair(n: int, dt: float = 0.0005, save_every: int = 4) -> Path:
    config = {
        "n": n,
        "viscosity": 0.1,
        "dt": float(dt),
        "final_time": 0.25,
        "save_every": int(save_every),
        "theta_values": [0.0, float(np.pi / 2.0)],
        "alpha": 0.0,
        "beta": 0.0,
        "precision": "complex128 Fourier state; float64 physical snapshots",
        "dealiasing": "componentwise two-thirds truncation",
        "projection": "Leray",
        "time_integrator": "classical RK4",
        "ckn": {"radius": 0.5, "time_interval": [0.0, 0.25], "saved_dt": float(dt * save_every), "pressure_centers_per_axis": 16, "C_centers": "all grid centers", "D_centers": "16^3 periodic lattice", "ball_subdivisions_per_axis": (12 if n <= 48 else 16), "space_quadrature": "periodic voxel-center quadrature with subcell cut-cell weights", "time_quadrature": "trapezoidal with every-other-snapshot coarsening check", "D_local_refinement": "all grid centers within +/-3 nodes of 16^3 lattice maximum"},
        "purpose": (
            "N=12 long-horizon integration check"
            if n == 12 else
            ("new N=48 reconstruction; not recovery of historical source" if n == 48 else "new N=64 reconstruction; not recovery of historical source")
        ),
    }
    cfg = T05Config(
        n=n, viscosity=config["viscosity"], dt=config["dt"],
        final_time=config["final_time"], save_every=config["save_every"]
    )
    steps = round(cfg.final_time / cfg.dt)
    save_steps = list(range(0, steps + 1, cfg.save_every))
    if save_steps[-1] != steps:
        save_steps.append(steps)
    times = np.asarray(save_steps, dtype=np.float64) * cfg.dt
    bytes_per_phase = len(times) * 3 * n**3 * np.dtype(np.float64).itemsize
    suffix = "" if (abs(dt - 0.0005) < 1e-15 and save_every == 4) else f"-dt{str(dt).replace(chr(46), chr(112))}"
    outdir = ROOT / "results" / "raw" / f"NS3D-T05-N{n}{suffix}-phase-pair"
    if outdir.exists():
        raise FileExistsError(f"refusing to overwrite existing evidence directory: {outdir}")
    free = shutil.disk_usage(outdir.parent if outdir.parent.exists() else ROOT).free
    required = 2 * bytes_per_phase + 512 * 1024**2
    if free < required:
        raise RuntimeError(
            f"insufficient free disk space: need at least {required} bytes, have {free}"
        )
    outdir.mkdir(parents=True, exist_ok=False)
    config_bytes = json.dumps(config, sort_keys=True, separators=(",", ":")).encode()
    report = {
        "study": f"NS3D-T05-new-reconstruction-N{n}",
        "status": "NEW_RECONSTRUCTION_RUN_NOT_HISTORICAL_REPRODUCTION",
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
        "snapshots": len(times),
        "snapshot_times": times.tolist(),
        "estimated_velocity_bytes_per_phase": bytes_per_phase,
        "phases": {},
    }

    for theta in config["theta_values"]:
        phase = "theta-0" if abs(theta) < 1e-14 else "theta-pi-over-2"
        array_path = outdir / f"{phase}-velocity.npy"
        trajectory = np.lib.format.open_memmap(
            array_path, mode="w+", dtype=np.float64,
            shape=(len(times), 3, n, n, n)
        )
        solver = T05Solver(cfg, theta, alpha=config["alpha"], beta=config["beta"])
        invariant_history = []
        pressure_comparison = []
        save_index = 0
        for step in range(steps + 1):
            if step in save_steps:
                time = step * cfg.dt
                velocity = solver.physical_velocity()
                trajectory[save_index] = velocity
                p_solver = solver.pressure_from_velocity()
                p_audit, _ = reconstruct_pressure(velocity)
                pressure_comparison.append({
                    "time": float(time),
                    "relative_l2": float(
                        np.linalg.norm((p_solver - p_audit).ravel()) /
                        max(np.linalg.norm(p_audit.ravel()), 1e-30)
                    ),
                    "absolute_linf": float(np.max(np.abs(p_solver - p_audit))),
                })
                invariant_history.append({
                    "time": float(time),
                    **solver.invariants(),
                    **solver.divergence_norms(),
                })
                save_index += 1
            if step < steps:
                solver.step()
            if step and step % 100 == 0:
                print(f"{phase}: completed step {step}/{steps}", flush=True)
        trajectory.flush()
        del trajectory, solver
        gc.collect()

        archived_velocity = np.load(array_path, mmap_mode="r")
        independent_audit = audit_trajectory(times, archived_velocity, cfg.viscosity)
        ckn_report = ckn_phase_diagnostics(
            times, archived_velocity, radius=0.5, pressure_centers_per_axis=16,
            ball_subdivisions=(12 if n <= 48 else 16)
        )
        report["phases"][phase] = {
            "theta": float(theta),
            "ckn": ckn_report,
            "velocity_file": array_path.name,
            "velocity_dtype": str(archived_velocity.dtype),
            "velocity_shape": list(archived_velocity.shape),
            "velocity_sha256": sha256(array_path),
            "invariant_history": invariant_history,
            "solver_vs_independent_pressure": pressure_comparison,
            "independent_audit": independent_audit,
        }
        del archived_velocity
        gc.collect()

    report_path = outdir / "run-report.json"
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    report_hash = sha256(report_path)
    (outdir / "run-report.json.sha256").write_text(
        f"{report_hash}  {report_path.name}\n"
    )
    print(f"report={report_path}")
    print(f"report_sha256={report_hash}")
    for phase, data in report["phases"].items():
        audit = data["independent_audit"]
        pressure_gap = data["solver_vs_independent_pressure"]
        print(
            f"{phase}: div_linf={max(x['div_linf'] for x in audit):.6e}, "
            f"pressure_poisson_linf={max(x['pressure_poisson_linf'] for x in audit):.6e}, "
            f"momentum_relative_l2={max(x['momentum_relative_l2'] for x in audit):.6e}, "
            f"pressure_gap_relative_l2={max(x['relative_l2'] for x in pressure_gap):.6e}"
        )
    return outdir


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, choices=(12, 48, 64), default=48)
    parser.add_argument("--dt", type=float, default=0.0005)
    parser.add_argument("--save-every", type=int, default=4)
    args = parser.parse_args()
    run_phase_pair(args.n, dt=args.dt, save_every=args.save_every)


if __name__ == "__main__":
    main()
