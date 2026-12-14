"""NS3D-T01: explicit eight-way ordered Fourier-triad partition.

This is a new, deterministic reconstruction protocol, not recovery of the
historical Deepnote coefficient serialization. The field is a real,
divergence-free trigonometric polynomial on the 2π-periodic cube.
"""
from __future__ import annotations

import itertools
import numpy as np

GROUPS = ("LLL", "LLH", "LHL", "LHH", "HLL", "HLH", "HHL", "HHH")


def deterministic_field(seed: int, max_component: int = 2):
    """Generate Hermitian, divergence-free Fourier coefficients."""
    if max_component < 1:
        raise ValueError("max_component must be positive")
    rng = np.random.default_rng(seed)
    modes = {}
    for k in itertools.product(range(-max_component, max_component + 1), repeat=3):
        if k == (0, 0, 0):
            continue
        first = next(value for value in k if value != 0)
        if first < 0:
            continue
        kv = np.asarray(k, dtype=float)
        raw = rng.normal(size=3) + 1j * rng.normal(size=3)
        value = raw - kv * (np.dot(kv, raw) / np.dot(kv, kv))
        value /= np.sqrt(np.vdot(value, value).real)
        modes[k] = value
        modes[tuple(-v for v in k)] = np.conjugate(value)
    return modes


def _derived_modes(velocity):
    omega, strain = {}, {}
    for k, value in velocity.items():
        kv = np.asarray(k, dtype=float)
        omega[k] = 1j * np.cross(kv, value)
        strain[k] = 0.5j * (np.outer(kv, value) + np.outer(value, kv))
    return omega, strain


def _ordered_triad_sum(velocity, omega, strain):
    """Unpartitioned convolution, kept separate as a completeness oracle."""
    total = 0.0j
    modes = tuple(velocity)
    for k, p, q in itertools.product(modes, repeat=3):
        if all(k[i] + p[i] + q[i] == 0 for i in range(3)):
            total += np.dot(omega[k], strain[p] @ omega[q])
    return total


def triad_partition(velocity, cutoff: float):
    """Partition ordered triples; L iff |wavevector| < cutoff."""
    if cutoff <= 0:
        raise ValueError("cutoff must be positive")
    omega, strain = _derived_modes(velocity)
    result = {name: 0.0j for name in GROUPS}
    modes = tuple(velocity)
    for k, p, q in itertools.product(modes, repeat=3):
        if not all(k[i] + p[i] + q[i] == 0 for i in range(3)):
            continue
        label = "".join(
            "L" if np.linalg.norm(mode) < cutoff else "H"
            for mode in (k, p, q)
        )
        result[label] += np.dot(omega[k], strain[p] @ omega[q])
    return result


def spectral_diagnostics(velocity, cutoff: float):
    omega, strain = _derived_modes(velocity)
    partition = triad_partition(velocity, cutoff)
    full_total = _ordered_triad_sum(velocity, omega, strain)
    partition_total = sum(partition.values())
    return {
        "partition": {key: float(value.real) for key, value in partition.items()},
        "P": float(full_total.real),
        "P_imaginary_residual": float(abs(full_total.imag)),
        "partition_sum_residual": float(abs(partition_total - full_total)),
    }


def aliasing_safe(n: int, max_component: int = 2) -> bool:
    """Cubic products cannot alias nonzero frequencies to zero if 3K < N."""
    if n < 1 or max_component < 0:
        raise ValueError("invalid grid or support")
    return 3 * max_component < n
