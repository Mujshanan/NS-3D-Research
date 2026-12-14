from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "recovery" / "NS-3D-02-independent-triad-partition.py"


def _run_recovered_experiment():
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def test_recovered_ns3d_02_physical_and_triad_identity():
    output = _run_recovered_experiment()
    match = re.search(r"physical-triad error = ([0-9.eE+-]+)", output)
    assert match is not None
    assert float(match.group(1)) < 1e-12


def test_recovered_ns3d_02_partition_aggregations_and_constraints():
    output = _run_recovered_experiment()
    match = re.search(
        r"8-to-6 error = ([0-9.eE+-]+) 6-to-4 error = ([0-9.eE+-]+)",
        output,
    )
    assert match is not None
    assert float(match.group(1)) < 1e-12
    assert float(match.group(2)) < 1e-12
    assert "Hermitian = 0.0" in output
    assert "divergence =" in output
    assert "imaginary =" in output
