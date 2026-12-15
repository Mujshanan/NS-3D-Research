import importlib.util
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).resolve().parents[1] / "experiments" / "RIPS-E21-G" / "tangent.py"
SPEC = importlib.util.spec_from_file_location("rips_e21g_tangent", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


def test_tangent_rhs_matches_rhs_central_difference():
    f = MODULE.E21F
    e20 = MODULE.E20
    layout = f.layouts(4)[5]
    z, _, _ = f.make_phase_pair(0.10, 111, 0.10, 4, layout)
    direction = np.fft.fft2(np.random.default_rng(19).standard_normal((e20.N, e20.N)))
    direction *= e20.DEALIAS
    direction[e20.ZERO] = 0.0
    eps = 1e-6
    fd = (e20.rhs(z + eps*direction, 0.10)
          - e20.rhs(z - eps*direction, 0.10)) / (2*eps)
    jvp = MODULE.tangent_rhs(z, direction, 0.10)
    scale = max(e20.spectral_norm(fd), e20.spectral_norm(jvp), 1e-14)
    assert e20.spectral_norm(fd-jvp) / scale < 2e-7


def test_discrete_rk4_tangent_matches_nonlinear_map_finite_difference():
    f = MODULE.E21F
    e20 = MODULE.E20
    layout = f.layouts(4)[5]
    z, _, _ = f.make_phase_pair(0.10, 111, 0.10, 4, layout)
    rng = np.random.default_rng(23)
    direction = np.fft.fft2(rng.standard_normal((e20.N, e20.N))) * e20.DEALIAS
    direction[e20.ZERO] = 0.0
    direction /= max(e20.spectral_norm(direction), 1e-14)
    old_dt = e20.DT
    try:
        e20.DT = 0.005
        _, _, error = MODULE.central_difference_jvp(
            z, direction, 0.10, steps=3, epsilon=1e-5
        )
    finally:
        e20.DT = old_dt
    assert error < 2e-7


def test_tangent_preserves_dealiased_zero_mean_subspace():
    f = MODULE.E21F
    e20 = MODULE.E20
    layout = f.layouts(4)[2]
    z, _, _ = f.make_phase_pair(0.10, 222, 0.20, 4, layout)
    direction = np.fft.fft2(np.random.default_rng(29).standard_normal((e20.N, e20.N)))
    direction *= e20.DEALIAS
    direction[e20.ZERO] = 0.0
    old_dt = e20.DT
    try:
        e20.DT = 0.005
        _, out = MODULE.integrate_tangent(z, direction, 0.10, 4)
    finally:
        e20.DT = old_dt
    assert out[e20.ZERO] == 0
    assert np.max(np.abs(out[~e20.DEALIAS])) == 0


def _real_spectral_inner(a, b):
    return float(np.real(np.vdot(a, b)) / MODULE.E20.N**4)


def _random_admissible(seed):
    e20 = MODULE.E20
    z = np.fft.fft2(np.random.default_rng(seed).standard_normal((e20.N, e20.N)))
    z *= e20.DEALIAS
    z[e20.ZERO] = 0.0
    return z


def test_rhs_adjoint_satisfies_transpose_identity():
    e20 = MODULE.E20
    z = _random_admissible(31)
    direction = _random_admissible(32)
    covector = _random_admissible(33)
    jvp = MODULE.tangent_rhs(z, direction, 0.10)
    vjp = MODULE.rhs_adjoint(z, covector, 0.10)
    lhs = _real_spectral_inner(covector, jvp)
    rhs = _real_spectral_inner(vjp, direction)
    assert abs(lhs-rhs) / max(abs(lhs), abs(rhs), 1e-12) < 2e-10


def test_discrete_rk4_adjoint_satisfies_one_step_transpose_identity():
    e20 = MODULE.E20
    z = _random_admissible(41)
    direction = _random_admissible(42)
    covector = _random_admissible(43)
    old_dt = e20.DT
    try:
        e20.DT = 0.005
        _, tangent = MODULE.tangent_rk4_step(z, direction, 0.10)
        adjoint = MODULE.adjoint_rk4_step(z, covector, 0.10)
    finally:
        e20.DT = old_dt
    lhs = _real_spectral_inner(covector, tangent)
    rhs = _real_spectral_inner(adjoint, direction)
    assert abs(lhs-rhs) / max(abs(lhs), abs(rhs), 1e-12) < 5e-10


def test_multistep_discrete_adjoint_matches_tangent_and_finite_difference():
    e20 = MODULE.E20
    z = _random_admissible(51)
    direction = _random_admissible(52)
    covector = _random_admissible(53)
    old_dt = e20.DT
    try:
        e20.DT = 0.005
        states = [z.copy()]
        x = z.copy()
        for _ in range(4):
            x = e20.rk4_step(x, 0.10)
            states.append(x.copy())
        _, tangent = MODULE.integrate_tangent(z, direction, 0.10, 4)
        adjoint = MODULE.integrate_adjoint(states, covector, 0.10)
        plus, _ = MODULE.integrate_tangent(z + 1e-5*direction,
                                           np.zeros_like(direction), 0.10, 4)
        minus, _ = MODULE.integrate_tangent(z - 1e-5*direction,
                                            np.zeros_like(direction), 0.10, 4)
        fd = (plus-minus)/(2e-5)
    finally:
        e20.DT = old_dt
    lhs = _real_spectral_inner(covector, tangent)
    rhs = _real_spectral_inner(adjoint, direction)
    assert abs(lhs-rhs) / max(abs(lhs), abs(rhs), 1e-12) < 2e-9
    grad_fd = _real_spectral_inner(covector, fd)
    assert abs(grad_fd-rhs) / max(abs(grad_fd), abs(rhs), 1e-12) < 2e-7


def test_sensor_adjoint_matches_point_sampling_pairing():
    e20 = MODULE.E20
    f = MODULE.E21F
    layout = f.layouts(4)[13]
    state = _random_admissible(61)
    weights = np.random.default_rng(62).standard_normal(len(layout["sensors"]))
    covector = MODULE.sensor_adjoint(weights, layout["sensors"])
    sampled = MODULE.sensor_jvp(state, layout["sensors"])
    lhs = _real_spectral_inner(covector, state)
    rhs = float(np.dot(weights, sampled))
    assert abs(lhs-rhs) / max(abs(lhs), abs(rhs), 1e-12) < 2e-12


def test_phase_nullspace_projector_is_observation_null_and_idempotent():
    f = MODULE.E21F
    layout = f.layouts(4)[17]
    rowspace, rank = MODULE.layout_rowspace(layout)
    state = _random_admissible(71)
    hidden = MODULE.project_hidden(state, rowspace)
    hidden_twice = MODULE.project_hidden(hidden, rowspace)
    sampled = MODULE.sensor_jvp(hidden, layout["sensors"])
    assert rank == 16
    assert np.max(np.abs(sampled)) < 2e-10
    err = MODULE.E20.spectral_norm(hidden-hidden_twice)
    assert err / max(MODULE.E20.spectral_norm(hidden), 1e-14) < 2e-10


def test_matrix_free_restricted_gramian_matches_explicit_sensor_matrix():
    f = MODULE.E21F
    e20 = MODULE.E20
    layout = f.layouts(4)[3]
    z0, _, meta = f.make_phase_pair(0.10, 111, 0.10, 4, layout)
    old_dt = e20.DT
    try:
        e20.DT = 0.005
        states = MODULE.primal_trajectory(z0, 0.10, steps=2)
        rowspace, rank = MODULE.layout_rowspace(layout)
        m = len(layout["sensors"])
        eye = np.eye(m)
        gram = np.column_stack([
            MODULE.restricted_gram_action(
                eye[:, j], states, 0.10, rowspace, layout["sensors"],
                normalization=np.sqrt(m)*meta["base_rms"]
            ) for j in range(m)
        ])
        symmetry_error = np.linalg.norm(gram-gram.T) / max(np.linalg.norm(gram), 1e-14)
        eigenvalues = np.linalg.eigvalsh(0.5*(gram+gram.T))
        estimate = MODULE.largest_restricted_sensitivity(
            states, 0.10, rowspace, layout["sensors"],
            normalization=np.sqrt(m)*meta["base_rms"],
            iterations=100, seed=73, tolerance=1e-8
        )
    finally:
        e20.DT = old_dt
    exact_sigma = np.sqrt(max(float(eigenvalues[-1]), 0.0))
    assert rank == 16
    assert symmetry_error < 2e-8
    assert eigenvalues[0] > -1e-9
    assert abs(estimate["sigma_max"]-exact_sigma) / max(exact_sigma, 1e-12) < 2e-4
