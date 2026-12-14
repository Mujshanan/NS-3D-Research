import importlib.util
from pathlib import Path

import numpy as np

SCRIPT = (Path(__file__).resolve().parents[1] / "experiments" /
          "NS2D-T04-E01-observation-fibre" / "run_experiment.py")
SPEC = importlib.util.spec_from_file_location("ns2d_t04_e01_observation_fibre", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


def test_sensor_operator_has_nontrivial_nullspace():
    assert MODULE.SENSOR_RANK == len(MODULE.SENSORS)
    assert MODULE.BASIS.shape[0] > MODULE.SENSOR_RANK
    assert MODULE.BASIS.shape[0] - MODULE.SENSOR_RANK > 0


def test_independent_hidden_perturbations_match_all_initial_sensors():
    a, b, metadata = MODULE.make_pair(0.1, 11, 0.1)
    assert metadata["initial_sensor_gap_normalized"] < MODULE.SENSOR_TOL
    assert metadata["initial_state_gap_normalized"] > 0.05
    assert np.allclose(MODULE.sensor_values(a), MODULE.sensor_values(b),
                       rtol=0.0, atol=1e-10)


def test_pair_is_dealiased_and_zero_mean():
    a, b, _ = MODULE.make_pair(0.05, 23, 0.2)
    assert np.all(np.isfinite(a))
    assert np.all(np.isfinite(b))
    assert abs(a[0, 0]) < 1e-12
    assert abs(b[0, 0]) < 1e-12
    assert np.allclose(a, MODULE.E20.DEALIAS * a)
    assert np.allclose(b, MODULE.E20.DEALIAS * b)


def test_short_run_reports_initial_and_future_observation_metrics():
    row = MODULE.evaluate_pair(0.1, 37, 0.1)
    assert row["initial_sensor_gap_normalized"] < MODULE.SENSOR_TOL
    assert row["sample_count"] > 1
    assert row["max_full_state_gap_normalized"] >= row["initial_state_gap_normalized"]
    assert row["max_sensor_gap_normalized"] >= 0.0
    assert row["max_relative_enstrophy_gap"] >= 0.0
