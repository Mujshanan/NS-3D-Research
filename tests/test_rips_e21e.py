import importlib.util
from pathlib import Path

SCRIPT=Path(__file__).resolve().parents[1]/"experiments"/"RIPS-E21-E"/"run_experiment.py"
SPEC=importlib.util.spec_from_file_location("rips_e21e",SCRIPT)
MODULE=importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)

def test_complete_phase_counts_and_cardinality():
    assert [len(MODULE.all_phases(m)) for m in MODULE.GRID_SIDES]==[144,36,9]
    assert sum(len(MODULE.all_phases(m)) for m in MODULE.GRID_SIDES)==189
    assert 24*189==4536

def test_phase_layout_preserves_count_spacing_and_uniqueness():
    for m in MODULE.GRID_SIDES:
        step=MODULE.N//m
        for ox,oy in MODULE.all_phases(m):
            points=MODULE.phase_layout(m,ox,oy)
            assert len(points)==m*m
            assert len(set(points))==m*m
            assert {i for i,j in points}==set((ox+k*step)%MODULE.N for k in range(m))
            assert {j for i,j in points}==set((oy+k*step)%MODULE.N for k in range(m))

def test_zero_phase_matches_e21c_sensor_points():
    for m,count in zip(MODULE.GRID_SIDES,(16,64,256)):
        assert set(MODULE.phase_layout(m,0,0))==set(MODULE.E21C.sensor_points(count))

def test_phase_offsets_are_fundamental_and_unique():
    for m in MODULE.GRID_SIDES:
        phases=MODULE.all_phases(m)
        assert len(phases)==len(set(phases))
        assert all(0<=x<MODULE.N//m and 0<=y<MODULE.N//m for x,y in phases)

def test_pair_phase_endpoints_include_initial_mismatch():
    a,b,meta=MODULE.E21C.make_pair(0.10,111,0.10)
    rows=MODULE.evaluate_pair(a,b,meta)
    assert len(rows)==189
    assert all(r["sample_count"]==81 for r in rows)
    zero=[r for r in rows if r["phase_is_unshifted"]]
    assert len(zero)==3
    assert all(r["initial_sensor_gap"]<=MODULE.INITIAL_ZERO_TOL for r in zero)
    assert all(r["max_sensor_gap"]>=r["initial_sensor_gap"] for r in rows)
    assert all(r["max_positive_growth_from_initial"]>=0 for r in rows)
