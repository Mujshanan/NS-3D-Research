import json, subprocess, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"experiments"/"NS3D-T02-TRIAD-PARTITION"/"audit_enstrophy_identity.py"
RESULT=ROOT/"results"/"raw"/"NS-3D-02-enstrophy-identity.json"

def test_instantaneous_enstrophy_identity_and_periodic_transport():
    run=subprocess.run([sys.executable,str(SCRIPT)],cwd=ROOT,check=True,capture_output=True,text=True)
    assert "PASS: periodic instantaneous enstrophy identity" in run.stdout
    record=json.loads(RESULT.read_text(encoding="utf-8"))
    assert record["passed"]
    assert all(v<=record["tolerance"] for v in record["residuals"].values())
