import importlib.util
from pathlib import Path
import numpy as np

SCRIPT=Path(__file__).resolve().parents[1]/"experiments"/"RIPS-E21-C"/"run_experiment.py"
SPEC=importlib.util.spec_from_file_location("rips_e21c",SCRIPT)
MODULE=importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)

def test_nested_sensor_grids_have_exact_unique_counts():
    grids={n:set(MODULE.sensor_points(n)) for n in (16,64,256)}
    assert {n:len(v) for n,v in grids.items()}=={16:16,64:64,256:256}
    assert grids[16] <= grids[64] <= grids[256]

def test_densest_observation_matrix_has_expected_rank_and_nullity():
    rowspace,rank,singular=MODULE.nullspace_data(MODULE.sensor_points(256))
    assert rank==255
    assert rowspace.shape==(255,MODULE.BASIS.shape[0])
    assert singular[-1]>0

def test_pair_is_initially_indistinguishable_at_all_resolutions():
    a,b,meta=MODULE.make_pair(0.10,111,0.10)
    assert meta["initial_state_gap_normalized"]>0.05
    assert set(meta["initial_sensor_mismatch_by_count"])=={"16","64","256"}
    assert max(meta["initial_sensor_mismatch_by_count"].values())<=MODULE.SENSOR_TOL
    assert meta["dense_nullspace_relative_residual"]<=MODULE.SENSOR_TOL
    assert np.isfinite(a).all() and np.isfinite(b).all()

def test_short_trajectory_reuses_same_pair_at_all_resolutions():
    a,b,meta=MODULE.make_pair(0.10,111,0.10)
    ta,tb=MODULE.integrate_pair(a,b,0.10,dt=0.01,sample_interval=0.02)
    rows=MODULE.evaluate_trajectory(meta,ta,tb,0.01,0.02)
    assert [r["sensor_count"] for r in rows]==[16,64,256]
    assert len({r["pair_id"] for r in rows})==1
    assert all(r["sample_count"]==len(ta) for r in rows)
    assert all(r["sampled_violation"]==(r["D_sensor"]>MODULE.EPSILON_SENSOR) for r in rows)

def test_preregistered_sample_counts():
    assert len(MODULE.SEEDS)*len(MODULE.NU_VALUES)*len(MODULE.PERTURBATION_LEVELS)==24
    assert 24*3==72
    assert len(MODULE.NU_VALUES)*len(MODULE.PERTURBATION_LEVELS)==4
    assert 4*3==12
