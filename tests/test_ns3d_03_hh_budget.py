import json
import subprocess
import sys
from pathlib import Path

def test_ns3d_03_hh_budget_matrix():
    script=Path("experiments/NS-3D-03-HH-BUDGET/run_diagnostic.py")
    subprocess.run([sys.executable,str(script)],check=True)
    data=json.loads(Path("results/raw/NS-3D-03-hh-budget.json").read_text())
    assert data["experiment"]=="NS-3D-03"
    assert data["case_count"]==24
    assert data["base_configuration_count"]==8
    assert data["independent_fields_per_configuration"]==3
    assert len(data["configuration_summary_eta2_0"])==8
    assert all(x["sample_count"]==3 for x in data["configuration_summary_eta2_0"])
    assert data["max_full_physical_triad_abs_error"]<2e-10
    assert all(r["E1_H"]>0 and r["D2_H"]>0 for r in data["cases"])
    assert all(r["HHH_ordered_triads"]>0 for r in data["cases"])
    assert all(r["eta2_diagnostics"]["0.0"]["C_required"]>=0 for r in data["cases"])
