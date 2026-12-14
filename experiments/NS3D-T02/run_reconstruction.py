"""Run and archive the NS3D-T02 coefficient-level reconstruction."""
from __future__ import annotations
import hashlib
import json
import platform
import subprocess
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from ns3d.t02 import spectral_diagnostics
from ns3d.t02_physical import physical_space_diagnostics

SOURCE_FILES = (
    ROOT / "src/ns3d/t02.py",
    ROOT / "src/ns3d/t02_physical.py",
    Path(__file__).resolve(),
)

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def git_commit() -> str | None:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return None

def main() -> None:
    phases = (0.0, 0.4487989505128276, 1.5707963267948966, 3.141592653589793)
    rows = []
    for theta in phases:
        spectral = spectral_diagnostics(theta)
        physical = physical_space_diagnostics(theta, n=8)
        rows.append({
            "theta": theta,
            "spectral": spectral,
            "physical_space": physical,
            "absolute_discrepancy": abs(spectral["P"] - physical["P"]),
        })
    payload = {
        "experiment": "NS3D-T02",
        "status": "NEW_RESULT",
        "interpretation": (
            "New explicit Fourier realization matching historical invariants and phase law; "
            "original historical script/coefficient convention remain unrecovered."
        ),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source_commit": git_commit(),
        "environment": {"python": platform.python_version(), "numpy": version("numpy")},
        "convention": "u(x)=sum_k U_k exp(i k dot x), 2pi-periodic cube, normalized spatial average",
        "physical_grid": [8, 8, 8],
        "source_sha256": {str(path.relative_to(ROOT)): sha256(path) for path in SOURCE_FILES},
        "results": rows,
        "validation": {
            "all_divergence_checks_below_1e-12": all(
                row["physical_space"]["divergence_max"] < 1e-12 for row in rows
            ),
            "max_spectral_physical_discrepancy": max(
                row["absolute_discrepancy"] for row in rows
            ),
        },
    }
    output = ROOT / "results/raw/NS3D-T02-reconstruction.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    digest = sha256(output)
    output.with_suffix(output.suffix + ".sha256").write_text(
        f"{digest}  {output.name}\n", encoding="utf-8"
    )
    print(json.dumps(payload, indent=2, sort_keys=True))
    print(f"\nSHA-256 {output.name}: {digest}")

if __name__ == "__main__":
    main()
