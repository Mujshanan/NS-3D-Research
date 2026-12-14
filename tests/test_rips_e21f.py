import importlib.util
from pathlib import Path
import numpy as np

SCRIPT=Path(__file__).resolve().parents[1]/"experiments"/"RIPS-E21-F"/"run_experiment.py"
SPEC=importlib.util.spec_from_file_location("rips_e21f",SCRIPT)
MODULE=importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)

def test_complete_phase_cardinality():
    assert [len(MODULE.layouts(s)) for s in MODULE.SIDES]==[144,36,9]

def test_phase_specific_pair_is_in_its_own_observation_fibre():
    side=4
    layout=MODULE.layouts(side)[7]
    a,b,meta=MODULE.make_phase_pair(0.10,111,0.10,side,layout)
    assert meta["initial_sensor_mismatch_normalized"]<=MODULE.INITIAL_TOL
    assert meta["full_state_gap_normalized"]>0
    assert meta["observation_rank"]==16
    assert meta["observation_nullity"]==MODULE.E21C.BASIS.shape[0]-16
    assert meta["p_null_residual_relative"]<=MODULE.INITIAL_TOL
    assert meta["q_null_residual_relative"]<=MODULE.INITIAL_TOL

def test_256_sensor_rank_and_nullity():
    layout=MODULE.layouts(16)[0]
    _,_,meta=MODULE.make_phase_pair(0.10,111,0.10,16,layout)
    assert meta["observation_rank"]==255
    assert meta["observation_nullity"]==MODULE.E21C.BASIS.shape[0]-255

def test_refinement_subset_is_preregistered_and_deduplicated():
    assert len(MODULE.refinement_layouts(4))==4
    assert len(MODULE.refinement_layouts(8))==4
    assert len(MODULE.refinement_layouts(16))==4

def test_cached_and_uncached_pair_construction_have_numerical_parity():
    layout=MODULE.layouts(4)[7]
    MODULE.clear_caches()
    cached_a,cached_b,cached_meta=MODULE.make_phase_pair(0.10,111,0.10,4,layout,use_cache=True)
    uncached_a,uncached_b,uncached_meta=MODULE.make_phase_pair(0.10,111,0.10,4,layout,use_cache=False)
    np.testing.assert_allclose(cached_a,uncached_a,rtol=1e-13,atol=1e-13)
    np.testing.assert_allclose(cached_b,uncached_b,rtol=1e-13,atol=1e-13)
    for key in ("observation_rank","observation_nullity","initial_sensor_mismatch_normalized",
                "full_state_gap_normalized","p_null_residual_relative","q_null_residual_relative"):
        assert np.isclose(cached_meta[key],uncached_meta[key],rtol=1e-13,atol=1e-13)
    assert MODULE._cached_base.cache_info().currsize == 1
    assert MODULE._cached_observation_rowspace.cache_info().currsize == 1
