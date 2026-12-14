"""Run the analytical phase table for NS3D-T02.

Run after installing the project:
    python experiments/NS3D-T02/run_analytic.py
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from ns3d.t02 import phase_table  # noqa: E402


if __name__ == "__main__":
    print(json.dumps({
        "experiment": "NS3D-T02",
        "status": "NEW_ANALYTICAL_RECONSTRUCTION",
        "historical_raw_quadrature_recovered": False,
        "results": phase_table(),
    }, indent=2, sort_keys=True))
