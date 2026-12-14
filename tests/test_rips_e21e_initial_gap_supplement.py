import importlib.util
from pathlib import Path

SCRIPT=Path(__file__).resolve().parents[1]/"experiments"/"RIPS-E21-E"/"analyze_initial_gap_supplement.py"
SPEC=importlib.util.spec_from_file_location("rips_e21e_initial_gap",SCRIPT)
MODULE=importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)

def test_supplement_separates_initial_gap_and_future_excess():
    a,b,meta=MODULE.E21C.make_pair(0.10,111,0.10)
    rows=MODULE.evaluate_pair_initial_gap(a,b,meta)
    assert len(rows)==189
    assert all(r["Dmax"]+1e-14>=r["D0"] for r in rows)
    for count in (16,64,256):
        origin=next(r for r in rows if r["sensor_count"]==count and
                    r["phase_dx"]==0 and r["phase_dy"]==0)
        assert origin["D0"]<=MODULE.E21C.SENSOR_TOL*2
