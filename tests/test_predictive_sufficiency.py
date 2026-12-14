import numpy as np
import pytest

from ns3d.predictive_sufficiency import enrichment_diagnostic, predictive_diameter


def test_equal_representation_can_hide_future_observable_difference():
    p = np.array([[0.0], [0.0], [1.0]])
    q = np.array([
        [[0.0], [0.0], [0.0]],
        [[0.0], [2.0], [3.0]],
        [[1.0], [1.0], [1.0]],
    ])
    result = predictive_diameter(p, q)
    assert result["identified"]
    assert result["matched_pair_count"] == 1
    assert result["diameter"] == pytest.approx(3.0)
    assert result["witness"] == {
        "state_i": 0, "state_j": 1, "worst_time_index": 2,
        "prediction_diameter": 3.0,
    }


def test_enrichment_removes_a_false_predictive_equivalence():
    base = np.array([[0.0], [0.0], [1.0]])
    enriched = np.array([[0.0, 0.0], [0.0, 1.0], [1.0, 0.0]])
    q = np.array([[[0.0], [0.0]], [[0.0], [4.0]], [[1.0], [1.0]]])
    result = enrichment_diagnostic(base, enriched, q)
    assert result["matched_pair_subset_verified"]
    assert result["diameter_nonincrease_verified"]
    assert result["base"]["diameter"] == pytest.approx(4.0)
    assert result["enriched"]["matched_pair_count"] == 0
    assert result["enriched"]["diameter"] is None


def test_positive_matching_tolerance_is_explicitly_nontransitive_semantics():
    p = np.array([[0.0], [0.09], [0.18]])
    q = np.zeros((3, 2, 1))
    result = predictive_diameter(p, q, matching_tolerance=0.1)
    assert result["matching_semantics"] == "pairwise_euclidean_neighborhood"
    assert result["matched_pair_count"] == 2


@pytest.mark.parametrize("p,q", [
    (np.array([0.0, 1.0]), np.zeros((2, 3, 1))),
    (np.zeros((2, 1)), np.zeros((2, 1))),
])
def test_invalid_shapes_are_rejected(p, q):
    with pytest.raises(ValueError):
        predictive_diameter(p, q)


def test_enrichment_must_preserve_base_coordinates():
    base = np.array([[0.0], [0.0]])
    bad = np.array([[0.0, 0.0], [1.0, 1.0]])
    q = np.zeros((2, 2, 1))
    with pytest.raises(ValueError, match="retain base features"):
        enrichment_diagnostic(base, bad, q)
