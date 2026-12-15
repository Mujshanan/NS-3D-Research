"""NS3D-T05 new Fourier-pseudospectral reconstruction.

This is a newly specified solver, not recovered historical source. The state is
stored in Fourier space (complex128); physical transforms use NumPy's FFT
normalization. The periodic domain is [0, 2*pi)^3.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np


@dataclass(frozen=True)
class T05Config:
    n: int = 24
    viscosity: float = 0.1
    dt: float = 5.0e-4
    final_time: float = 0.25
    save_every: int = 4

    def validate(self) -> None:
        if self.n < 12 or self.n % 2:
            raise ValueError("n must be an even integer >= 12")
        if self.viscosity <= 0 or self.dt <= 0 or self.final_time <= 0:
            raise ValueError("viscosity, dt, and final_time must be positive")
        if self.save_every < 1:
            raise ValueError("save_every must be >= 1")
        steps = self.final_time / self.dt
        if not math.isclose(steps, round(steps), rel_tol=0.0, abs_tol=1e-10):
            raise ValueError("final_time must be an integer multiple of dt")


class T05Solver:
    """Dealiased Fourier pseudospectral incompressible Navier-Stokes solver."""

    def __init__(self, config: T05Config, theta: float, alpha: float = 0.0,
                 beta: float = 0.0):
        config.validate()
        self.config = config
        self.theta = float(theta)
        self.alpha = float(alpha)
        self.beta = float(beta)
        n = config.n
        freq = np.fft.fftfreq(n, d=1.0 / n)
        self.kx, self.ky, self.kz = np.meshgrid(freq, freq, freq, indexing="ij")
        self.k2 = self.kx**2 + self.ky**2 + self.kz**2
        cutoff = n // 3
        self.mask = ((np.abs(self.kx) <= cutoff) &
                     (np.abs(self.ky) <= cutoff) &
                     (np.abs(self.kz) <= cutoff))
        self.mask[0, 0, 0] = True
        self.u_hat = self._initial_state()

    def _initial_state(self) -> np.ndarray:
        n = self.config.n
        x = 2.0 * np.pi * np.arange(n) / n
        X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
        u = np.empty((3, n, n, n), dtype=np.float64)
        u[0] = 1.5 * np.cos(Z)
        u[1] = 2.0 * np.cos(X + self.alpha) + 0.5 * np.cos(
            2.0 * X + self.theta + 2*self.alpha
        )
        u[2] = 3.0 * np.cos(Y + self.beta)
        return np.fft.fftn(u, axes=(1, 2, 3)).astype(np.complex128)

    def _derivative_hat(self, field_hat: np.ndarray, axis: int) -> np.ndarray:
        wave = (self.kx, self.ky, self.kz)[axis]
        return 1j * wave * field_hat

    def _physical_gradient(self, state_hat: np.ndarray) -> np.ndarray:
        grad = np.empty((3, 3, self.config.n, self.config.n, self.config.n),
                        dtype=np.float64)
        for i in range(3):
            for j in range(3):
                grad[i, j] = np.fft.ifftn(
                    self._derivative_hat(state_hat[i], j)
                ).real
        return grad

    def pressure_from_velocity(self, state_hat: np.ndarray | None = None) -> np.ndarray:
        """Reconstruct zero-mean pressure from the dealiased Poisson source."""
        state = self.u_hat if state_hat is None else state_hat
        grad = self._physical_gradient(state)
        source = np.zeros((self.config.n,) * 3, dtype=np.float64)
        for i in range(3):
            for j in range(3):
                source += grad[j, i] * grad[i, j]
        source_hat = np.fft.fftn(source) * self.mask
        p_hat = np.zeros_like(source_hat, dtype=np.complex128)
        nonzero = self.k2 > 0
        p_hat[nonzero] = source_hat[nonzero] / self.k2[nonzero]
        p = np.fft.ifftn(p_hat).real
        return p - p.mean()

    def rhs(self, state_hat: np.ndarray) -> np.ndarray:
        u = np.stack([np.fft.ifftn(state_hat[i]).real for i in range(3)])
        grad = self._physical_gradient(state_hat)
        conv_hat = np.empty_like(state_hat)
        for i in range(3):
            conv = sum(u[j] * grad[i, j] for j in range(3))
            conv_hat[i] = np.fft.fftn(conv)
        conv_hat *= self.mask[None, ...]
        dot = self.kx * conv_hat[0] + self.ky * conv_hat[1] + self.kz * conv_hat[2]
        projected = conv_hat.copy()
        nonzero = self.k2 > 0
        for i, wave in enumerate((self.kx, self.ky, self.kz)):
            projected[i, nonzero] -= wave[nonzero] * dot[nonzero] / self.k2[nonzero]
        projected[:, ~self.mask] = 0.0
        return -projected - self.config.viscosity * self.k2[None, ...] * state_hat

    def step(self) -> None:
        dt = self.config.dt
        u = self.u_hat
        k1 = self.rhs(u)
        k2 = self.rhs(u + 0.5 * dt * k1)
        k3 = self.rhs(u + 0.5 * dt * k2)
        k4 = self.rhs(u + dt * k3)
        self.u_hat = u + (dt / 6.0) * (k1 + 2*k2 + 2*k3 + k4)
        self.u_hat[:, ~self.mask] = 0.0

    def physical_velocity(self, state_hat: np.ndarray | None = None) -> np.ndarray:
        state = self.u_hat if state_hat is None else state_hat
        return np.stack([np.fft.ifftn(state[i]).real for i in range(3)])

    def invariants(self, state_hat: np.ndarray | None = None) -> dict[str, float]:
        state = self.u_hat if state_hat is None else state_hat
        u = self.physical_velocity(state)
        grad = self._physical_gradient(state)
        omega0 = grad[2, 1] - grad[1, 2]
        omega1 = grad[0, 2] - grad[2, 0]
        omega2 = grad[1, 0] - grad[0, 1]
        return {
            "energy": float(np.mean(np.sum(u*u, axis=0))),
            "enstrophy": float(np.mean(omega0**2 + omega1**2 + omega2**2)),
            "cubic_moment": float(np.mean(u[1]**3)),
        }

    def divergence_norms(self, state_hat: np.ndarray | None = None) -> dict[str, float]:
        state = self.u_hat if state_hat is None else state_hat
        div_hat = (self._derivative_hat(state[0], 0) +
                   self._derivative_hat(state[1], 1) +
                   self._derivative_hat(state[2], 2))
        div = np.fft.ifftn(div_hat).real
        return {"div_l2": float(np.sqrt(np.mean(div**2))),
                "div_linf": float(np.max(np.abs(div)))}

    def run(self) -> list[dict]:
        steps = round(self.config.final_time / self.config.dt)
        records = []
        for step in range(steps + 1):
            if step % self.config.save_every == 0 or step == steps:
                records.append({
                    "time": float(step * self.config.dt),
                    **self.invariants(),
                    **self.divergence_norms(),
                })
            if step < steps:
                self.step()
        return records


def initial_condition_metadata(theta: float, alpha: float = 0.0,
                               beta: float = 0.0) -> dict:
    """Return exact analytic invariants for the specified phase fibre."""
    return {
        "theta": float(theta), "alpha": float(alpha), "beta": float(beta),
        "energy": 7.75, "enstrophy": 8.125,
        "cubic_moment": float(1.5 * math.cos(theta)),
    }
