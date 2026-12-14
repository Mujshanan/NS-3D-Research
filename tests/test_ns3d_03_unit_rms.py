from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "experiments" / "NS-3D-03-HH-BUDGET" / "run_unit_rms_followup.py"
SPEC = spec_from_file_location("unit_rms_followup", SCRIPT)
MODULE = module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


def test_unit_rms_followup_predeclared_matrix_has_40_cases():
    count = sum(
        sum(1 for kc in MODULE.KC_VALUES if kc < kmax) * len(MODULE.SEEDS)
        for kmax in MODULE.KMAX_VALUES
    )
    assert count == 40
    assert len(MODULE.KMAX_VALUES) == 3
    assert len(MODULE.KC_VALUES) == 3
    assert len(MODULE.SEEDS) == 5


def test_unit_rms_followup_configuration_is_deterministic():
    assert MODULE.N == 24
    assert MODULE.NU == 0.1
    assert MODULE.TOL == 1e-9
