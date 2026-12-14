import importlib.util
from pathlib import Path
import numpy as np

SCRIPT=Path(__file__).resolve().parents[1]/"experiments"/"RIPS-E21-E"/"run_experiment.py"
SPEC=importlib.util.spec_from_file_location("rips_e21e",SCRIPT)
MODULE=importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)

def test_complete_phase_counts_and_periodic_coordinates():
    expected={4:144,8:36,16:9}
    for side,count in expected.items():
        layouts=MODULE.phase_layouts(side)
        assert len(layouts)==count
        assert len({(v["dx"],v["dy"]) for v in layouts})==count
        assert all(len(v["x_indices"])==side and len(v["y_indices"])==side for v in layouts)
        assert all(np.all(np.diff(v["x_indices"])%MODULE.N==MODULE.N//side) for v in layouts)
        assert all(np.all(np.diff(v["y_indices"])%MODULE.N==MODULE.N//side) for v in layouts)

def test_zero_phase_exactly_matches_e21c_sensor_grid():
    for side,count in ((4,16),(8,64),(16,256)):
        origin=next(v for v in MODULE.phase_layouts(side) if v["dx"]==0 and v["dy"]==0)
        points=tuple((int(i),int(j)) for i in origin["x_indices"] for j in origin["y_indices"])
        assert points==MODULE.E21C.sensor_points(count)

def test_phase_translation_preserves_density_and_periodicity():
    for side in MODULE.SIDES:
        for layout in MODULE.phase_layouts(side):
            assert len(set(layout["x_indices"]))==side
            assert len(set(layout["y_indices"]))==side
            assert np.all((layout["x_indices"]>=0)&(layout["x_indices"]<MODULE.N))
            assert np.all((layout["y_indices"]>=0)&(layout["y_indices"]<MODULE.N))

def test_one_pair_returns_all_189_layout_outcomes_and_origin_reproduces():
    a,b,meta=MODULE.E21C.make_pair(0.10,111,0.10)
    ta,tb=MODULE.E21C.integrate_pair(a,b,meta["nu"],MODULE.E21C.BASELINE_DT,
                                     MODULE.E21C.BASELINE_SAMPLE_INTERVAL)
    expected_rows=MODULE.E21C.evaluate_trajectory(meta,ta,tb,MODULE.E21C.BASELINE_DT,
                                                  MODULE.E21C.BASELINE_SAMPLE_INTERVAL)
    rows=MODULE.evaluate_pair(a,b,meta)
    assert len(rows)==189
    assert sum(r["sensor_count"]==16 for r in rows)==144
    assert sum(r["sensor_count"]==64 for r in rows)==36
    assert sum(r["sensor_count"]==256 for r in rows)==9
    for count in (16,64,256):
        row=next(r for r in rows if r["sensor_count"]==count and r["phase_dx"]==0 and r["phase_dy"]==0)
        reference=next(r for r in expected_rows if r["sensor_count"]==count)
        assert abs(row["D_sensor"]-reference["D_sensor"])<1e-12
