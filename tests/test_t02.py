import math

import pytest

from ns3d.t02 import D2, E1, phase_table, stretching


def test_recorded_invariants_are_fixed():
    assert E1 == 9.0
    assert D2 == 46.0


@pytest.mark.parametrize(
    ("theta", "expected"),
    [(0.0, 0.0), (math.pi / 2.0, -2.0), (math.pi, 0.0)],
)
def test_recorded_phase_values(theta, expected):
    assert stretching(theta) == pytest.approx(expected, abs=1e-14)


def test_phase_changes_stretching_without_changing_recorded_invariants():
    rows = phase_table()
    assert len(rows) == 3
    assert {row["E1"] for row in rows} == {9.0}
    assert {row["D2"] for row in rows} == {46.0}
    assert rows[0]["P"] == pytest.approx(0.0, abs=1e-14)
    assert rows[1]["P"] == pytest.approx(-2.0, abs=1e-14)
    assert rows[2]["P"] == pytest.approx(0.0, abs=1e-14)
