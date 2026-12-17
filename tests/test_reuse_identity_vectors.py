import json
from pathlib import Path

FIXTURE = (
    Path(__file__).parents[1]
    / "formalization"
    / "GATTS-CMI"
    / "conformance"
    / "reuse_identity_vectors.json"
)


def first_changed(recorded, current):
    for index, (left, right) in enumerate(zip(recorded, current)):
        if left != right:
            return index
    if len(recorded) != len(current):
        return min(len(recorded), len(current))
    return None


def test_shared_reuse_identity_vectors():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    assert data["schema_version"] == "gatts-reuse-conformance-v1"
    assert data["vectors"]

    for vector in data["vectors"]:
        recorded = vector["recorded"]
        current = vector["current"]
        changed = first_changed(recorded, current)
        release = recorded == current

        assert changed == vector["expected_first_changed_index"], vector["id"]
        assert release is vector["expected_release"], vector["id"]
        assert (
            changed
            == vector["expected_reverification_from"]
        ), vector["id"]
