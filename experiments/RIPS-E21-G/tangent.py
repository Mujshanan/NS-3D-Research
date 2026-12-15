"""E21-G discrete tangent-linear diagnostics for the E21-F Fourier-Galerkin model.

This first implementation stage differentiates the *actual RK4 time-discrete
map*. The adjoint stage is intentionally separate and will not be claimed
until its transpose identity is independently tested.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
F_PATH = ROOT / "experiments" / "RIPS-E21-F" / "run_experiment.py"
SPEC = importlib.util.spec_from_file_location("rips_e21g_e21f", F_PATH)
E21F = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(E21F)
E20 = E21F.E20


def tangent_rhs(z: np.ndarray, dz: np.ndarray, nu: float) -> np.ndarray:
    """Exact directional derivative of E20.rhs at z in direction dz."""
    ux, uy = E20.velocity_hat(z)
    dux, duy = E20.velocity_hat(dz)

    ux_phys = np.fft.ifft2(ux).real
    uy_phys = np.fft.ifft2(uy).real
    dux_phys = np.fft.ifft2(dux).real
    duy_phys = np.fft.ifft2(duy).real

    ox = np.fft.ifft2(1j * E20.KX * z).real
    oy = np.fft.ifft2(1j * E20.KY * z).real
    dox = np.fft.ifft2(1j * E20.KX * dz).real
    doy = np.fft.ifft2(1j * E20.KY * dz).real

    dadv = np.fft.fft2(
        dux_phys * ox + ux_phys * dox
        + duy_phys * oy + uy_phys * doy
    )
    out = E20.DEALIAS * (-dadv - nu * E20.K2 * dz)
    out[E20.ZERO] = 0.0
    return out


def tangent_rk4_step(z: np.ndarray, dz: np.ndarray, nu: float) -> tuple[np.ndarray, np.ndarray]:
    """Advance state and its tangent with the same discrete RK4 stages."""
    h = E20.DT
    k1 = E20.rhs(z, nu)
    l1 = tangent_rhs(z, dz, nu)

    z2, d2 = z + 0.5*h*k1, dz + 0.5*h*l1
    k2 = E20.rhs(z2, nu)
    l2 = tangent_rhs(z2, d2, nu)

    z3, d3 = z + 0.5*h*k2, dz + 0.5*h*l2
    k3 = E20.rhs(z3, nu)
    l3 = tangent_rhs(z3, d3, nu)

    z4, d4 = z + h*k3, dz + h*l3
    k4 = E20.rhs(z4, nu)
    l4 = tangent_rhs(z4, d4, nu)

    z_next = z + (h/6.0) * (k1 + 2*k2 + 2*k3 + k4)
    dz_next = dz + (h/6.0) * (l1 + 2*l2 + 2*l3 + l4)
    z_next[E20.ZERO] = 0.0
    dz_next[E20.ZERO] = 0.0
    return E20.DEALIAS * z_next, E20.DEALIAS * dz_next


def integrate_tangent(
    z0: np.ndarray, dz0: np.ndarray, nu: float, steps: int
) -> tuple[np.ndarray, np.ndarray]:
    """Integrate the baseline and tangent for an integer number of RK4 steps."""
    if steps < 0:
        raise ValueError("steps must be nonnegative")
    z, dz = z0.copy(), dz0.copy()
    for _ in range(steps):
        z, dz = tangent_rk4_step(z, dz, nu)
    return z, dz


def central_difference_jvp(
    z0: np.ndarray, direction: np.ndarray, nu: float, steps: int, epsilon: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compare tangent output with a central finite difference of the RK4 map."""
    if epsilon <= 0:
        raise ValueError("epsilon must be positive")
    _, tangent = integrate_tangent(z0, direction, nu, steps)
    plus, _ = integrate_tangent(z0 + epsilon*direction, np.zeros_like(direction), nu, steps)
    minus, _ = integrate_tangent(z0 - epsilon*direction, np.zeros_like(direction), nu, steps)
    fd = (plus - minus) / (2.0*epsilon)
    scale = max(E20.spectral_norm(fd), E20.spectral_norm(tangent), 1e-14)
    relative_error = E20.spectral_norm(fd - tangent) / scale
    return tangent, fd, float(relative_error)


def sensor_jvp(
    dz: np.ndarray, sensors: tuple[tuple[int, int], ...]
) -> np.ndarray:
    """Linearized sensor readings for a real-space vorticity perturbation."""
    return E21F.E21C.sample_field(np.fft.ifft2(dz).real, sensors)


def rhs_adjoint(z: np.ndarray, lam: np.ndarray, nu: float) -> np.ndarray:
    """Transpose of the real-state RHS Jacobian under the Parseval inner product.

    The input covector is projected onto the dealiased, zero-mean state space.
    The formula is the adjoint of the same pseudospectral products and spectral
    derivatives used by E20.rhs.
    """
    lam_hat = E20.DEALIAS * lam
    lam_hat[E20.ZERO] = 0.0
    mu = np.fft.ifft2(lam_hat).real
    q = np.fft.ifft2(z).real

    qx = np.fft.ifft2(1j * E20.KX * z).real
    qy = np.fft.ifft2(1j * E20.KY * z).real
    mux = np.fft.ifft2(1j * E20.KX * lam_hat).real
    muy = np.fft.ifft2(1j * E20.KY * lam_hat).real
    ux_hat, uy_hat = E20.velocity_hat(z)
    ux = np.fft.ifft2(ux_hat).real
    uy = np.fft.ifft2(uy_hat).real

    # Adjoint of -u(v) . grad(q). The implemented velocity map is
    # ux=+i*Ky/K2*v and uy=-i*Kx/K2*v, hence Lx^T=Delta^{-1} d_y
    # and Ly^T=-Delta^{-1} d_x.
    a_hat = np.fft.fft2(-mu * qx)
    b_hat = np.fft.fft2(-mu * qy)
    velocity_part = (-1j * E20.KY * a_hat + 1j * E20.KX * b_hat) / E20.K2SAFE

    # Adjoint of -u(q) . grad(v) is div(mu*u(q)); div(u)=0.
    transport_part = np.fft.fft2(ux * mux + uy * muy)
    out = E20.DEALIAS * (
        velocity_part + transport_part - nu * E20.K2 * lam_hat
    )
    out[E20.ZERO] = 0.0
    return out


def adjoint_rk4_step(z: np.ndarray, lam_next: np.ndarray, nu: float) -> np.ndarray:
    """Apply the exact reverse-mode transpose of one implemented RK4 step."""
    h = E20.DT

    # Reconstruct the exact primal RK4 computational graph.
    k1 = E20.rhs(z, nu)
    z2 = z + 0.5*h*k1
    k2 = E20.rhs(z2, nu)
    z3 = z + 0.5*h*k2
    k3 = E20.rhs(z3, nu)
    z4 = z + h*k3

    # The final primal projection is self-adjoint.
    bar_out = E20.DEALIAS * lam_next
    bar_out[E20.ZERO] = 0.0

    bar_z = bar_out.copy()
    bar_k1 = (h/6.0) * bar_out
    bar_k2 = (h/3.0) * bar_out
    bar_k3 = (h/3.0) * bar_out
    bar_k4 = (h/6.0) * bar_out

    bar_z4 = rhs_adjoint(z4, bar_k4, nu)
    bar_z += bar_z4
    bar_k3 += h * bar_z4

    bar_z3 = rhs_adjoint(z3, bar_k3, nu)
    bar_z += bar_z3
    bar_k2 += 0.5*h * bar_z3

    bar_z2 = rhs_adjoint(z2, bar_k2, nu)
    bar_z += bar_z2
    bar_k1 += 0.5*h * bar_z2

    bar_z += rhs_adjoint(z, bar_k1, nu)
    bar_z = E20.DEALIAS * bar_z
    bar_z[E20.ZERO] = 0.0
    return bar_z


def integrate_adjoint(
    states: list[np.ndarray], terminal_covector: np.ndarray, nu: float
) -> np.ndarray:
    """Propagate a terminal covector backward through stored forward states.

    states must contain x_0,...,x_n, with each x_{j+1} produced by the
    same E20 RK4 step and timestep used to create this trajectory.
    """
    if len(states) < 1:
        raise ValueError("states must contain at least the initial state")
    lam = terminal_covector.copy()
    for j in range(len(states)-2, -1, -1):
        lam = adjoint_rk4_step(states[j], lam, nu)
    return lam


def layout_rowspace(layout: dict) -> tuple[np.ndarray, int]:
    """Return an orthonormal row-space basis for this exact sensor phase."""
    matrix = E21F.E21C.observation_matrix(layout["sensors"])
    _, singular, vh = np.linalg.svd(matrix, full_matrices=False)
    if singular.size == 0 or singular[0] == 0:
        return np.empty((0, E21F.E21C.BASIS.shape[0])), 0
    rank = int(np.sum(singular > singular[0] * E21F.RANK_TOL))
    return vh[:rank].copy(), rank


def project_hidden(z: np.ndarray, rowspace: np.ndarray) -> np.ndarray:
    """Orthogonally project a dealiased state onto the initial sensor nullspace."""
    field = np.fft.ifft2(z).real
    basis_flat = E21F.E21C.BASIS_FLAT
    # Every retained real sine/cosine basis vector has grid norm squared N^2/2.
    coeff = (2.0 / E20.N**2) * (basis_flat @ field.reshape(-1))
    if rowspace.size:
        coeff -= rowspace.T @ (rowspace @ coeff)
    hidden_field = (coeff @ basis_flat).reshape(E20.N, E20.N)
    out = np.fft.fft2(hidden_field)
    out *= E20.DEALIAS
    out[E20.ZERO] = 0.0
    return out


def sensor_adjoint(
    weights: np.ndarray, sensors: tuple[tuple[int, int], ...]
) -> np.ndarray:
    """Adjoint of unnormalized point sampling under the Parseval state inner product."""
    if len(weights) != len(sensors):
        raise ValueError("one sensor weight is required per sensor")
    grid = np.zeros((E20.N, E20.N), dtype=float)
    for weight, (i, j) in zip(weights, sensors):
        grid[i, j] += float(weight)
    # Parseval's spectral inner product is the physical grid mean; N^2
    # compensates for the unnormalized sum in the sensor-space pairing.
    out = np.fft.fft2((E20.N**2) * grid)
    out *= E20.DEALIAS
    out[E20.ZERO] = 0.0
    return out

def primal_trajectory(z0: np.ndarray, nu: float, steps: int) -> list[np.ndarray]:
    """Store x_0,...,x_n for a later exact discrete-adjoint sweep."""
    if steps < 0:
        raise ValueError("steps must be nonnegative")
    states = [z0.copy()]
    x = z0.copy()
    for _ in range(steps):
        x = E20.rk4_step(x, nu)
        states.append(x.copy())
    return states


def restricted_gram_action(
    sensor_weights: np.ndarray,
    states: list[np.ndarray],
    nu: float,
    rowspace: np.ndarray,
    sensors: tuple[tuple[int, int], ...],
    normalization: float = 1.0,
) -> np.ndarray:
    """Apply B B^T to sensor-space weights without forming the large matrix."""
    if normalization <= 0:
        raise ValueError("normalization must be positive")
    terminal_covector = sensor_adjoint(
        np.asarray(sensor_weights, dtype=float) / normalization, sensors
    )
    initial_covector = integrate_adjoint(states, terminal_covector, nu)
    hidden_covector = project_hidden(initial_covector, rowspace)
    _, terminal_tangent = integrate_tangent(
        states[0], hidden_covector, nu, len(states)-1
    )
    return sensor_jvp(terminal_tangent, sensors) / normalization


def largest_restricted_sensitivity(
    states: list[np.ndarray],
    nu: float,
    rowspace: np.ndarray,
    sensors: tuple[tuple[int, int], ...],
    normalization: float = 1.0,
    iterations: int = 40,
    seed: int = 20261215,
    tolerance: float = 1e-9,
) -> dict[str, float | int | str | bool]:
    """Estimate sigma_max by fully reorthogonalized matrix-free Lanczos."""
    if iterations < 1:
        raise ValueError("iterations must be positive")
    if tolerance <= 0:
        raise ValueError("tolerance must be positive")
    rng = np.random.default_rng(seed)
    q = rng.standard_normal(len(sensors))
    q /= np.linalg.norm(q)
    q_previous = np.zeros_like(q)
    beta_previous = 0.0
    basis: list[np.ndarray] = []
    diagonal: list[float] = []
    off_diagonal: list[float] = []
    eigenvalue = 0.0
    residual = float("inf")
    used = 0

    for used in range(1, min(iterations, len(sensors))+1):
        basis.append(q.copy())
        image = restricted_gram_action(
            q, states, nu, rowspace, sensors, normalization
        )
        work = image - beta_previous*q_previous
        alpha = float(np.dot(q, work))
        work -= alpha*q
        for vector in basis:
            work -= float(np.dot(vector, work))*vector
        beta = float(np.linalg.norm(work))
        diagonal.append(alpha)
        tri = np.diag(np.asarray(diagonal, dtype=float))
        if off_diagonal:
            off = np.asarray(off_diagonal, dtype=float)
            tri += np.diag(off, 1) + np.diag(off, -1)
        values, vectors = np.linalg.eigh(tri)
        index = int(np.argmax(values))
        eigenvalue = float(values[index])
        residual = float(beta*abs(vectors[-1, index]))
        if residual <= tolerance*max(abs(eigenvalue), 1e-14):
            break
        if beta <= 1e-14:
            residual = 0.0
            break
        off_diagonal.append(beta)
        q_previous, q = q, work/beta
        beta_previous = beta

    return {
        "sigma_max": float(np.sqrt(max(eigenvalue, 0.0))),
        "gram_eigenvalue": eigenvalue,
        "eigen_residual": residual,
        "iterations": used,
        "converged": bool(residual <= tolerance*max(abs(eigenvalue), 1e-14)),
        "normalization": float(normalization),
        "method": "matrix_free_fully_reorthogonalized_lanczos_on_BBT",
    }
