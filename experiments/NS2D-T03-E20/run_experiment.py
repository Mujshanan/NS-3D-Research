"""Empirical finite-horizon determining-cutoff study for 2D periodic NS.

This is a bounded, finite-dimensional Fourier--Galerkin experiment. Sampled
pair maxima are lower bounds on the true fibre supremum; sampled passes are
not certificates.
"""
from __future__ import annotations

import hashlib
import json
import platform
from pathlib import Path

import numpy as np

N = 24
NU_VALUES = (0.20, 0.10, 0.05)
HORIZONS = (0.20, 0.40, 0.80)
CUTOFFS = (1, 2, 3, 4, 5, 6, 8, 10)
PAIR_COUNT = 3
DT = 0.004
FORCE_AMPLITUDE = 0.02
ENSTROPHY_RMS_CAP = 1.0
SEED = 20261214
EPSILON = 0.05


def spectral_grid(n: int = N):
    k = np.fft.fftfreq(n, d=1.0 / n)
    kx, ky = np.meshgrid(k, k, indexing="ij")
    k2 = kx * kx + ky * ky
    dealias = (np.abs(kx) < n / 3) & (np.abs(ky) < n / 3)
    return kx, ky, k2, dealias


def rhs(omega_hat, nu, kx, ky, k2, mask, forcing_hat):
    safe = np.where(k2 == 0, 1.0, k2)
    uhat = 1j * ky * omega_hat / safe
    vhat = -1j * kx * omega_hat / safe
    u = np.fft.ifft2(uhat).real
    v = np.fft.ifft2(vhat).real
    wx = np.fft.ifft2(1j * kx * omega_hat).real
    wy = np.fft.ifft2(1j * ky * omega_hat).real
    adv_hat = np.fft.fft2(u * wx + v * wy)
    out = (-adv_hat - nu * k2 * omega_hat + forcing_hat) * mask
    out[0, 0] = 0.0
    return out


def integrate(initial_hat, nu, horizon, grid, dt=DT):
    kx, ky, k2, mask, forcing_hat = grid
    steps = int(round(horizon / dt))
    if not np.isclose(steps * dt, horizon):
        raise ValueError("horizon must be an integer multiple of dt")
    w = initial_hat.copy()
    samples = []
    sample_every = max(1, steps // 20)
    for step in range(steps + 1):
        if step % sample_every == 0 or step == steps:
            samples.append(w.copy())
        if step == steps:
            break
        k1 = rhs(w, nu, kx, ky, k2, mask, forcing_hat)
        k2v = rhs(w + 0.5 * dt * k1, nu, kx, ky, k2, mask, forcing_hat)
        k3 = rhs(w + 0.5 * dt * k2v, nu, kx, ky, k2, mask, forcing_hat)
        k4 = rhs(w + dt * k3, nu, kx, ky, k2, mask, forcing_hat)
        w = (w + dt * (k1 + 2*k2v + 2*k3 + k4) / 6.0) * mask
        w[0, 0] = 0.0
    return samples


def make_pair(kcut, rng, kx, ky, k2, dealias):
    radius = np.sqrt(k2)
    low = (radius <= kcut) & dealias
    high = dealias & ~low
    # One shared low-mode field; two independently sampled unresolved tails.
    shared = np.fft.fft2(rng.standard_normal((N, N)))
    shared *= low
    shared[0, 0] = 0.0
    tails = []
    low_rms = float(np.sqrt(np.mean(np.fft.ifft2(shared).real**2)))
    low_scale = min(0.25 / max(low_rms, 1e-14), 1.0)
    shared *= low_scale
    for _ in range(2):
        tail = np.fft.fft2(rng.standard_normal((N, N))) * high
        tail[0, 0] = 0.0
        tail_rms = float(np.sqrt(np.mean(np.fft.ifft2(tail).real**2)))
        budget = max(ENSTROPHY_RMS_CAP**2 - 0.25**2, 0.0) ** 0.5
        tail *= min(budget / max(tail_rms, 1e-14), 1.0)
        tails.append((shared + tail) * dealias)
    return tails


def observable_series(states, kx, ky, k2):
    """Normalized full-state RMS, enstrophy, and upper-band enstrophy."""
    radius = np.sqrt(k2)
    out = {"full_state_rms": [], "enstrophy": [], "upper_band_enstrophy": []}
    for w in states:
        field = np.fft.ifft2(w).real
        out["full_state_rms"].append(field)
        out["enstrophy"].append(float(0.5 * np.mean(field**2)))
        upper = radius >= 3.0
        upper_field = np.fft.ifft2(w * upper).real
        out["upper_band_enstrophy"].append(float(0.5 * np.mean(upper_field**2)))
    return out


def run():
    rng = np.random.default_rng(SEED)
    kx, ky, k2, mask = spectral_grid()
    y = 2 * np.pi * np.arange(N) / N
    force = -FORCE_AMPLITUDE * np.cos(y)[None, :] * np.ones((N, 1))
    forcing_hat = np.fft.fft2(force) * mask
    grid = (kx, ky, k2, mask, forcing_hat)
    max_component = int(np.max(np.abs(kx[mask])))
    full_cutoff = int(np.ceil(np.sqrt(2) * max_component))
    cutoffs = tuple(sorted(set(CUTOFFS + (full_cutoff,))))
    records = []
    for nu in NU_VALUES:
        for kcut in cutoffs:
            pair_series = []
            for pair_id in range(PAIR_COUNT):
                initial = make_pair(kcut, rng, kx, ky, k2, mask)
                # Integrate to the maximum horizon once; shorter horizons are prefixes.
                trajectories = [integrate(w, nu, max(HORIZONS), grid) for w in initial]
                pair_series.append(trajectories)
            for horizon in HORIZONS:
                for observable in ("full_state_rms", "enstrophy", "upper_band_enstrophy"):
                    worst = -1.0
                    witness = None
                    for pair_id, trajectories in enumerate(pair_series):
                        ntime = min(len(x) for x in trajectories)
                        times = np.linspace(0.0, max(HORIZONS), ntime)
                        indices = np.where(times <= horizon + 1e-12)[0]
                        a = observable_series(trajectories[0], kx, ky, k2)[observable]
                        b = observable_series(trajectories[1], kx, ky, k2)[observable]
                        for ti in indices:
                            if observable == "full_state_rms":
                                gap = float(np.sqrt(np.mean((a[ti] - b[ti])**2)))
                            else:
                                gap = abs(float(a[ti]) - float(b[ti]))
                            if gap > worst:
                                worst = gap
                                witness = {"pair_id": pair_id, "time": float(times[ti])}
                    records.append({
                        "nu": nu, "horizon": horizon, "cutoff": kcut,
                        "observable": observable, "sampled_diameter_lower_bound": worst,
                        "epsilon": EPSILON, "sampled_pass": bool(worst <= EPSILON),
                        "witness": witness, "pair_count": PAIR_COUNT,
                        "matched_low_modes_exact": True,
                    })
    # A sampled cutoff is the first K whose sampled maximum passes. It is not
    # a certified Lambda because the pair supremum was not globally optimized.
    summaries = []
    for nu in NU_VALUES:
        for horizon in HORIZONS:
            for observable in ("full_state_rms", "enstrophy", "upper_band_enstrophy"):
                subset = [r for r in records if r["nu"] == nu and r["horizon"] == horizon
                          and r["observable"] == observable]
                passing = [r["cutoff"] for r in subset if r["sampled_pass"]]
                summaries.append({
                    "nu": nu, "horizon": horizon, "observable": observable,
                    "epsilon": EPSILON,
                    "first_sampled_passing_cutoff": min(passing) if passing else None,
                    "cutoff_is_certified": False,
                    "full_galerkin_cutoff": full_cutoff,
                })
    payload = {
        "experiment": "NS2D-T03-E20",
        "classification": "NEW_RESULT_IF_EXECUTED; empirical finite-dimensional diagnostic",
        "scope": "2D periodic dealiased Fourier-Galerkin; bounded initial enstrophy; finite horizons",
        "configuration": {
            "N": N, "nu_values": NU_VALUES, "horizons": HORIZONS,
            "cutoffs": cutoffs, "pair_count_per_cutoff": PAIR_COUNT,
            "dt": DT, "force_amplitude": FORCE_AMPLITUDE,
            "initial_vorticity_rms_cap": ENSTROPHY_RMS_CAP,
            "epsilon": EPSILON, "seed": SEED,
            "dealiasing": "strict componentwise two-thirds mask: abs(k_i) < N/3",
            "matching": "identical Fourier coefficients for every retained |k| <= K",
            "observable_metrics": {
                "full_state_rms": "spatial RMS distance between vorticity fields",
                "enstrophy": "absolute difference in 0.5*mean(omega^2)",
                "upper_band_enstrophy": "absolute difference in enstrophy at |k| >= 3",
            },
            "admissible_set": "sampled real, zero-mean, dealiased vorticity fields with initial RMS <= 1",
            "full_galerkin_cutoff": full_cutoff,
        },
        "interpretation": {
            "sampled_diameter": "lower bound on the true supremum over the declared admissible set",
            "sampled_pass": "not a certificate; unsampled pairs may violate the tolerance",
            "counterexample": "a sampled_diameter_lower_bound > epsilon refutes the cutoff for that tested pair",
            "full_state_initial_tail": "t=0 full-state spread is part of the metric and may dominate the cutoff",
            "continuum_claim": False,
            "global_attractor_claim": False,
            "viscosity_uniform_bound_claim": False,
        },
        "summaries": summaries,
        "records": records,
        "runtime": {"python": platform.python_version(), "numpy": np.__version__},
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    digest = hashlib.sha256(encoded).hexdigest()
    payload["sha256_of_payload_without_hash_field"] = digest
    out = Path("results/raw/NS2D-T03-E20.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n")
    Path(str(out) + ".sha256").write_text(digest + "  " + out.name + "\n")
    print(json.dumps({"output": str(out), "sha256": digest,
                      "record_count": len(records), "summary_count": len(summaries),
                      "full_galerkin_cutoff": full_cutoff}, sort_keys=True))


if __name__ == "__main__":
    run()
