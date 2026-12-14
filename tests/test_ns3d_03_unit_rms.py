import json, subprocess, sys
from pathlib import Path

def test_ns3d_03_unit_rms_followup():
    subprocess.run([sys.executable,"experiments/NS-3D-03-HH-BUDGET/run_unit_rms_followup.py"],check=True)
    data=json.loads(Path("results/raw/NS-3D-03-unit-RMS.json").read_text())
    assert data["case_count"]==40
    assert data["max_physical_triad_identity_error"]<1e-9
    assert len(data["cutoff_summary"])==8
    assert all(x["cases"]==5 for x in data["cutoff_summary"])
    assert all(r["E1_H"]>0 and r["D2_H"]>0 for r in data["cases"])
    assert all(r["HHH_triads"]>0 for r in data["cases"])
    assert all(r["C_HH_required_eta0"]>=0 for r in data["cases"])
    assert all(abs(r["velocity_rms_after_normalization"]-1)<1e-12 for r in data["cases"])
