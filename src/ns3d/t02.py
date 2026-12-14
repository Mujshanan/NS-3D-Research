"""Analytical core of NS3D-T02.

Historical record:
    E1 = 9
    D2 = 46
    P(theta) = -2 sin(theta)

The original Fourier coefficient convention is not yet recovered. This module
therefore implements only the recorded analytical phase law; it does not claim
to reproduce the historical physical-space quadrature.
"""
from __future__ import annotations

import math


E1 = 9.0
D2 = 46.0


def stretching(theta: float) -> float:
    """Return the recorded phase-dependent stretching value -2 sin(theta)."""
    return -2.0 * math.sin(theta)


def phase_table() -> list[dict[str, float]]:
    """Evaluate the three canonical phases used in the historical report."""
    phases = (0.0, math.pi / 2.0, math.pi)
    return [
        {"theta": theta, "E1": E1, "D2": D2, "P": stretching(theta)}
        for theta in phases
    ]
