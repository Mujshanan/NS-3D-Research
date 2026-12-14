import importlib.util
from pathlib import Path
import numpy as np

SCRIPT=(Path(__file__).resolve().parents[1]/"experiments"/"RIPS-E21-B"/"run_experiment.py")
SPEC=importlib.util.spec_from_file_location("rips_e21b",SCRIPT)
MODULE=importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)

def test_both_sensor_layouts_have_full_row_rank():
    for layout in MODULE.LAYOUTS:
        sensors,rowspace,rank,singular=MODULE.layout_data(layout)
        assert len(sensors)==16 and rank==16
        assert rowspace.shape==(16,MODULE.BASIS.shape[0])
        assert singular[-1]>0

def test_initial_pairs_match_sensors_for_both_layouts():
    for layout in MODULE.LAYOUTS:
        a,b,sensors,meta=MODULE.make_pair(0.1,101,0.1,layout)
        assert meta["initial_sensor_gap_normalized"]<=MODULE.SENSOR_TOL
        assert meta["initial_state_gap_normalized"]>0.05
        assert np.allclose(MODULE.sensor_values(a,sensors),MODULE.sensor_values(b,sensors),
                           rtol=0.0,atol=1e-10)

def test_coupling_vanishes_for_retained_only_state():
    rng=np.random.default_rng(4)
    z=MODULE.P8*np.fft.fft2(rng.standard_normal((MODULE.N,MODULE.N)))
    cn,cd=MODULE.coupling_metrics(z)
    assert cn<1e-12 and np.isfinite(cd)

def test_short_pair_run_reports_declared_metrics():
    row=MODULE.evaluate_pair(0.1,101,0.1,"baseline",dt=0.01,sample_every=2)
    assert row["initial_sensor_gap_normalized"]<=MODULE.SENSOR_TOL
    assert row["sample_count"]>1
    assert row["max_sensor_gap_normalized"]>=0
    assert row["c8_max_pair"]>=0 and row["j8_pair_max"]>=0
    assert row["sampled_violation"]==(row["max_sensor_gap_normalized"]>MODULE.EPSILON_SENSOR)
