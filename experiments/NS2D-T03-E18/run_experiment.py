#!/usr/bin/env python3
"""NS2D-T03-E18: finite-horizon enstrophy ambiguity in a 2D Fourier–Galerkin model.

The initial pairs share all retained low Fourier modes and have independently
drawn, equal-L2-norm unresolved tails. This is finite-dimensional evidence only.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

N = 48
NU, FORCE_AMPLITUDE, HORIZON, DT = 0.1, 0.02, 1.0, 0.0025
CUTOFFS = (1, 2, 3)
TAIL_LEVELS = (0.002, 0.005, 0.01, 0.02)
ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "results" / "raw"


def build_model():
    modes = np.fft.fftfreq(N, d=1 / N).astype(int)
    kx, ky = np.meshgrid(modes, modes, indexing="ij")
    k2 = kx**2 + ky**2
    k2safe = k2.copy()
    k2safe[0, 0] = 1.0
    mask = (np.abs(kx) < N // 3) & (np.abs(ky) < N // 3)
    mask[0, 0] = False
    y = 2 * np.pi * np.arange(N) / N
    xx, yy = np.meshgrid(y, y, indexing="ij")
    force_hat = np.fft.fft2(-FORCE_AMPLITUDE * np.cos(yy), norm="forward")
    force_hat[~mask] = 0
    base = np.fft.fft2(-(FORCE_AMPLITUDE / NU) * np.cos(yy), norm="forward")
    base[~mask] = 0
    return kx, ky, k2, k2safe, mask, force_hat, base


KX, KY, K2, K2SAFE, MASK, FORCE_HAT, BASE = build_model()


def velocity_hat(z):
    uh = 1j * KY * z / K2SAFE
    vh = -1j * KX * z / K2SAFE
    uh[0, 0] = 0
    vh[0, 0] = 0
    return uh, vh


def rhs(z):
    uh, vh = velocity_hat(z)
    ox = np.fft.ifft2(1j * KX * z).real
    oy = np.fft.ifft2(1j * KY * z).real
    u = np.fft.ifft2(uh).real
    v = np.fft.ifft2(vh).real
    adv = np.fft.fft2(u * ox + v * oy, norm="forward")
    out = -adv - NU * K2 * z + FORCE_HAT
    out[~MASK] = 0
    out[0, 0] = 0
    return out


def rk4_step(z, h):
    a = rhs(z)
    b = rhs(z + 0.5 * h * a)
    c = rhs(z + 0.5 * h * b)
    d = rhs(z + h * c)
    return z + (h / 6) * (a + 2 * b + 2 * c + d)


def integrate(z0, horizon=HORIZON, step=DT):
    nsteps = int(round(horizon / step))
    if not np.isclose(nsteps * step, horizon, rtol=0, atol=1e-12):
        raise ValueError("horizon must be an integer multiple of timestep")
    z = z0.copy()
    states = [z.copy()]
    stride = max(1, int(round(0.02 / step)))
    for j in range(nsteps):
        z = rk4_step(z, step)
        if (j + 1) % stride == 0 or j == nsteps - 1:
            states.append(z.copy())
    return np.asarray(states)


def enstrophy(z):
    omega = np.fft.ifft2(z).real
    return float(0.5 * np.mean(omega**2))


def omega_l2(z, selector=None):
    selected = z if selector is None else np.where(selector, z, 0)
    return float(np.sqrt(np.mean(np.fft.ifft2(selected).real**2)))


def random_tail(seed, cutoff, target):
    rng = np.random.default_rng(seed)
    z = np.fft.fft2(rng.standard_normal((N, N)), norm="forward")
    low = K2 <= cutoff**2 + 1e-12
    high = MASK & (~low)
    z = np.where(high, z, 0)
    norm = omega_l2(z)
    if norm <= 1e-30:
        raise RuntimeError("random tail has zero norm")
    z *= target / norm
    return z


def hermitian_residual(z):
    neg = np.roll(np.roll(z[::-1, ::-1], 1, axis=0), 1, axis=1)
    return float(np.max(np.abs(z - np.conjugate(neg))))


def run():
    rows = []
    refinement = []
    selected_plot = None
    for m in CUTOFFS:
        low = K2 <= m * m + 1e-12
        high = MASK & (~low)
        lambda_low_max = float(np.max(K2[low]))
        lambda_high_min = float(np.min(K2[high]))
        for j, amp in enumerate(TAIL_LEVELS):
            za = BASE + random_tail(1000 + 10 * m + j, m, amp)
            zb = BASE + random_tail(2000 + 10 * m + j, m, amp)
            low_gap = omega_l2(za - zb, low)
            tail_a = omega_l2(za, high)
            tail_b = omega_l2(zb, high)
            A = integrate(za)
            B = integrate(zb)
            EA = np.asarray([enstrophy(state) for state in A])
            EB = np.asarray([enstrophy(state) for state in B])
            gaps = np.abs(EA - EB)
            rows.append({
                "cutoff_m": m,
                "tail_target": amp,
                "initial_low_mode_gap": low_gap,
                "tail_A": tail_a,
                "tail_B": tail_b,
                "initial_enstrophy_gap": float(gaps[0]),
                "final_enstrophy_gap": float(gaps[-1]),
                "max_enstrophy_gap": float(np.max(gaps)),
                "max_gap_over_tail_sum": float(np.max(gaps) / max(tail_a + tail_b, 1e-30)),
                "lambda_low_max": lambda_low_max,
                "lambda_high_min": lambda_high_min,
                "spectral_band_gap": lambda_high_min - lambda_low_max,
                "hermitian_residual_A": hermitian_residual(za),
                "hermitian_residual_B": hermitian_residual(zb),
            })
            if m == 2 and j == len(TAIL_LEVELS) - 1:
                selected_plot = {
                    "times": np.linspace(0.0, HORIZON, len(EA)).tolist(),
                    "enstrophy_A": EA.tolist(),
                    "enstrophy_B": EB.tolist(),
                    "absolute_gap": gaps.tolist(),
                }
                Af = integrate(za, step=DT / 2)
                Bf = integrate(zb, step=DT / 2)
                coarse = float(gaps[-1])
                fine = abs(enstrophy(Af[-1]) - enstrophy(Bf[-1]))
                refinement.append({
                    "dt": DT,
                    "final_gap_dt": coarse,
                    "dt_half": DT / 2,
                    "final_gap_dt_half": fine,
                    "relative_change": abs(fine - coarse) / max(fine, 1e-30),
                })

    payload = {
        "experiment": "NS2D-T03-E18",
        "classification": "NEW_FINITE_DIMENSIONAL_DIAGNOSTIC",
        "model": {
            "equation": "2D periodic incompressible vorticity equation",
            "domain": "[0,2pi]^2",
            "grid_N": N,
            "nu": NU,
            "forcing_amplitude": FORCE_AMPLITUDE,
            "horizon": HORIZON,
            "dt": DT,
            "dealiasing": "strict componentwise two-thirds Fourier mask; boundary modes at |k_i|=N/3 excluded",
            "integrator": "classical RK4",
            "conventional_Grashof_L2": float(np.sqrt(2) * np.pi * FORCE_AMPLITUDE / NU**2),
        },
        "protocol": {
            "cutoffs": list(CUTOFFS),
            "tail_levels": list(TAIL_LEVELS),
            "pairs": len(rows),
            "seed_A": "1000 + 10*m + tail_level_index",
            "seed_B": "2000 + 10*m + tail_level_index",
            "low_modes_identical_by_construction": True,
            "tail_L2_norms_equalized_to_target": True,
        },
        "cases": rows,
        "timestep_refinement": refinement,
        "selected_trajectory_m2_tail002": selected_plot,
        "claim_boundary": (
            "Finite-dimensional dealiased Fourier-Galerkin experiment only. "
            "Initial states are not certified to lie on the continuum global attractor. "
            "Empirical ratios are not rigorous attractor constants and do not establish "
            "the continuum theorem, Fourier injectivity on the global attractor, or blow-up."
        ),
    }
    RAW.mkdir(parents=True, exist_ok=True)
    out = RAW / "NS2D-T03-E18.json"
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    (RAW / "NS2D-T03-E18.json.sha256").write_text(f"{digest}  {out.name}\n", encoding="ascii")
    print(json.dumps({
        "output": str(out.relative_to(ROOT)),
        "sha256": digest,
        "cases": len(rows),
        "max_low_mode_gap": max(r["initial_low_mode_gap"] for r in rows),
        "max_initial_enstrophy_gap": max(r["initial_enstrophy_gap"] for r in rows),
        "max_finite_horizon_enstrophy_gap": max(r["max_enstrophy_gap"] for r in rows),
        "timestep_refinement": refinement,
    }, indent=2))
    return payload


if __name__ == "__main__":
    run()
