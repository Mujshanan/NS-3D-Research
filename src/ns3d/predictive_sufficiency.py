"""Finite-sample diagnostics for predictive sufficiency.

This module evaluates a supplied collection of states, representations, and
predicted observables. It does not integrate Navier–Stokes or certify a
continuum/universal predictive-sufficiency statement.
"""
from __future__ import annotations

import numpy as np


def _validated_arrays(representations, predictions):
    p = np.asarray(representations, dtype=float)
    q = np.asarray(predictions, dtype=float)
    if p.ndim != 2:
        raise ValueError("representations must have shape (n_states, n_features)")
    if q.ndim != 3:
        raise ValueError("predictions must have shape (n_states, n_times, n_outputs)")
    if p.shape[0] != q.shape[0]:
        raise ValueError("representations and predictions must have the same state count")
    if p.shape[0] < 2 or p.shape[1] < 1 or q.shape[1] < 1 or q.shape[2] < 1:
        raise ValueError("at least two states, one feature, one time, and one output are required")
    if not np.isfinite(p).all() or not np.isfinite(q).all():
        raise ValueError("inputs must contain only finite values")
    return p, q


def predictive_diameter(representations, predictions, matching_tolerance: float = 0.0):
    """Measure prediction spread among states with matching representations.

    For tolerance zero, matching is exact row equality. For positive tolerance,
    a pair matches when its Euclidean representation distance is <= tolerance.
    The latter is a pairwise-neighborhood diagnostic, not an equivalence
    relation (closeness need not be transitive).
    """
    p, q = _validated_arrays(representations, predictions)
    if matching_tolerance < 0 or not np.isfinite(matching_tolerance):
        raise ValueError("matching_tolerance must be finite and nonnegative")

    matched_pairs = []
    maximum = -1.0
    witness = None
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            distance = float(np.linalg.norm(p[i] - p[j]))
            matches = np.array_equal(p[i], p[j]) if matching_tolerance == 0 else distance <= matching_tolerance
            if not matches:
                continue
            spread_by_time = np.linalg.norm(q[i] - q[j], axis=1)
            time_index = int(np.argmax(spread_by_time))
            spread = float(spread_by_time[time_index])
            matched_pairs.append({
                "state_i": i,
                "state_j": j,
                "representation_distance": distance,
                "prediction_diameter": spread,
                "worst_time_index": time_index,
            })
            if spread > maximum:
                maximum = spread
                witness = {
                    "state_i": i,
                    "state_j": j,
                    "worst_time_index": time_index,
                    "prediction_diameter": spread,
                }

    return {
        "matching_tolerance": float(matching_tolerance),
        "matching_semantics": "exact_row_equality" if matching_tolerance == 0 else "pairwise_euclidean_neighborhood",
        "matched_pair_count": len(matched_pairs),
        "identified": bool(matched_pairs),
        "diameter": None if not matched_pairs else float(maximum),
        "witness": witness,
        "matched_pairs": matched_pairs,
    }


def enrichment_diagnostic(base_representation, enriched_representation, predictions):
    """Compare finite-sample matched-pair sets before and after enrichment.

    Enrichment must preserve the base coordinates as its leading columns.
    The exact-match relation is used so that the mathematical subset property
    is meaningful without introducing non-transitive tolerance neighborhoods.
    """
    base, q = _validated_arrays(base_representation, predictions)
    enriched, _ = _validated_arrays(enriched_representation, predictions)
    if enriched.shape[1] <= base.shape[1]:
        raise ValueError("enriched representation must add at least one feature")
    if enriched.shape[0] != base.shape[0] or not np.array_equal(enriched[:, :base.shape[1]], base):
        raise ValueError("enriched representation must retain base features unchanged")

    before = predictive_diameter(base, q)
    after = predictive_diameter(enriched, q)
    before_pairs = {(x["state_i"], x["state_j"]) for x in before["matched_pairs"]}
    after_pairs = {(x["state_i"], x["state_j"]) for x in after["matched_pairs"]}
    if not after_pairs.issubset(before_pairs):
        raise AssertionError("enrichment created a matched pair absent from the base representation")

    return {
        "base": before,
        "enriched": after,
        "matched_pair_subset_verified": True,
        "diameter_nonincrease_verified": (
            after["diameter"] is None
            or before["diameter"] is None
            or after["diameter"] <= before["diameter"] + 1e-14
        ),
    }
