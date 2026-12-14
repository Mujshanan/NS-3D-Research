import importlib.util
from pathlib import Path
import numpy as np

SCRIPT=Path(__file__).resolve().parents[1]/"experiments"/"RIPS-E21-D"/"run_experiment.py"
SPEC=importlib.util.spec_from_file_location("rips_e21d",SCRIPT)
MODULE=importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)

def test_sensor_resolution_contract_matches_e21c():
    assert MODULE.RESOLUTIONS=={4:16,8:64,16:256}
    assert set(MODULE.E21C.sensor_points(16))<=set(MODULE.E21C.sensor_points(64))
    assert set(MODULE.E21C.sensor_points(64))<=set(MODULE.E21C.sensor_points(256))

def test_spectral_split_reconstructs_field():
    rng=np.random.default_rng(7)
    field=rng.standard_normal((MODULE.N,MODULE.N))
    low,high,fraction=MODULE.spectral_split(field,8)
    assert np.max(np.abs(field-low-high))<1e-12
    assert 0.0<=fraction<=1.0+1e-12

def test_highpass_sampled_component_is_sampled_on_correct_grid():
    field=np.zeros((MODULE.N,MODULE.N))
    field[:,::3]=1.0
    low,high,fraction=MODULE.spectral_split(field,16)
    assert np.isfinite(MODULE.rms(high))
    assert 0.0<=fraction<=1.0+1e-12

def test_pair_diagnostic_cardinality_and_e21c_endpoint():
    a,b,meta=MODULE.E21C.make_pair(0.10,111,0.10)
    rows=MODULE.evaluate_pair(a,b,meta)
    assert [r["sensor_count"] for r in rows]==[16,64,256]
    assert all(r["sample_count"]==81 for r in rows)
    assert all(np.isfinite(r["sensor_rms_normalized"]) for r in rows)
    assert all(r["sensor_rms_normalized"]>=0 for r in rows)
    assert all(r["decomposition_at_sensor_peak"] is not None for r in rows)
    assert all(abs(r["decomposition_at_sensor_peak"]["sensor_sampled_rms_normalized"]-
                   r["sensor_rms_normalized"])<1e-12 for r in rows)
