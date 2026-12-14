"""NS2D-T03-E20 finite-horizon observable cutoff study.

Finite-dimensional dealiased 2D periodic vorticity Galerkin model. The
reported sampled maximum is a lower bound on the true fiber supremum; passing
a finite sample is not a certificate.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

N = 48
NU_VALUES = (0.20, 0.10, 0.05, 0.025)
HORIZONS = (0.2, 0.4, 0.8, 1.6)
CUTOFFS = tuple(range(1, 9))
TOLERANCES = (0.05, 0.10, 0.20)
SEEDS = (11, 23, 37)
FORCE = 0.02
DT = 0.005
SAMPLE_EVERY = 2
KX, KY = np.meshgrid(np.fft.fftfreq(N, d=1/N),
                     np.fft.fftfreq(N, d=1/N), indexing="ij")
K2 = KX**2 + KY**2
K2SAFE = K2.copy()
K2SAFE[0, 0] = 1.0
DEALIAS = (np.abs(KX) < N/3) & (np.abs(KY) < N/3)
ZERO = (K2 == 0)


def low_mask(k: int) -> np.ndarray:
    return (np.sqrt(K2) <= k) & (~ZERO)


def spectral_norm(z: np.ndarray) -> float:
    return float(np.sqrt(np.sum(np.abs(z)**2) / N**4))


def velocity_hat(z: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    return 1j * KY * z / K2SAFE, -1j * KX * z / K2SAFE


def rhs(z: np.ndarray, nu: float) -> np.ndarray:
    ux, uy = velocity_hat(z)
    ux_phys = np.fft.ifft2(ux).real
    uy_phys = np.fft.ifft2(uy).real
    ox = np.fft.ifft2(1j*KX*z).real
    oy = np.fft.ifft2(1j*KY*z).real
    adv = np.fft.fft2(ux_phys*ox + uy_phys*oy)
    force = np.fft.fft2(-FORCE*np.cos(2*np.pi*np.arange(N)[None, :]/N)
                        * np.ones((N, 1)))
    out = DEALIAS * (-adv - nu*K2*z + force)
    out[ZERO] = 0.0
    return out


def rk4_step(z: np.ndarray, nu: float) -> np.ndarray:
    k1 = rhs(z, nu)
    k2 = rhs(z + 0.5*DT*k1, nu)
    k3 = rhs(z + 0.5*DT*k2, nu)
    k4 = rhs(z + DT*k3, nu)
    out = z + (DT/6)*(k1 + 2*k2 + 2*k3 + k4)
    out[ZERO] = 0.0
    return DEALIAS * out


def _tail(rng: np.random.Generator, k: int, style: str) -> np.ndarray:
    allowed = DEALIAS & (~low_mask(k))
    if style == "gaussian":
        h = np.fft.fft2(rng.standard_normal((N, N)))
        h *= allowed
    elif style == "single_shell":
        shell = allowed & (np.sqrt(K2) >= k + 1) & (np.sqrt(K2) < k + 2)
        h = np.zeros((N, N), dtype=complex)
        h[shell] = 1.0
        h = np.fft.ifft2(h).real
        h = np.fft.fft2(h)
    elif style == "sparse":
        h = np.zeros((N, N), dtype=complex)
        indices = np.argwhere(allowed)
        if len(indices):
            for i, j in indices[rng.choice(len(indices), size=min(8, len(indices)), replace=False)]:
                h[i, j] = 1.0
                h[(-i) % N, (-j) % N] = 1.0
    else:
        raise ValueError(f"unknown tail style: {style}")
    h *= allowed
    return h * (0.20 / max(spectral_norm(h), 1e-14))


def initial_pair(k: int, seed: int, tail_style: str = "gaussian") -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    common = np.fft.fft2(rng.standard_normal((N, N))) * low_mask(k)
    tails = [_tail(rng, k, tail_style), _tail(rng, k, tail_style)]
    y = 2*np.pi*np.arange(N)/N
    laminar = np.fft.fft2(-FORCE/0.10 * np.cos(y)[None, :] * np.ones((N, 1)))
    a, b = common + tails[0] + laminar, common + tails[1] + laminar
    a[ZERO] = b[ZERO] = 0.0
    return DEALIAS*a, DEALIAS*b


def observables(z: np.ndarray) -> dict[str, float]:
    # Parseval-normalized spectral enstrophy and full-state vorticity L2.
    enstrophy = 0.5 * float(np.sum(np.abs(z)**2) / N**4)
    bands = {
        "band_enstrophy_1_3": 0.5*float(np.sum(np.abs(z[(np.sqrt(K2)>=1)&(np.sqrt(K2)<4)])**2)/N**4),
        "band_enstrophy_4_8": 0.5*float(np.sum(np.abs(z[(np.sqrt(K2)>=4)&(np.sqrt(K2)<9)])**2)/N**4),
    }
    return {"enstrophy": enstrophy, **bands}


def dissipation_proxies(z: np.ndarray, cutoff: int) -> dict[str, float]:
    radial = np.sqrt(K2)
    enstrophy_spectrum = np.abs(z)**2
    energy_spectrum = enstrophy_spectrum / K2SAFE
    def k99(power: np.ndarray) -> float:
        order = np.argsort(radial.ravel())
        cumulative = np.cumsum(power.ravel()[order])
        total = float(cumulative[-1]) if cumulative.size else 0.0
        return float(radial.ravel()[order[min(
            int(np.searchsorted(cumulative, 0.99*total)), len(order)-1)]]) if total else 0.0
    high = DEALIAS & (~low_mask(cutoff))
    total_z = float(np.sum(enstrophy_spectrum)/N**4)
    total_e = float(np.sum(energy_spectrum)/N**4)
    high_z = float(np.sum(enstrophy_spectrum[high])/N**4)
    high_e = float(np.sum(energy_spectrum[high])/N**4)
    return {
        "k99_energy_spectrum": k99(energy_spectrum),
        "k99_enstrophy_spectrum": k99(enstrophy_spectrum),
        "high_mode_enstrophy_fraction": high_z/max(total_z, 1e-14),
        "high_mode_energy_fraction": high_e/max(total_e, 1e-14),
    }


def integrate(z: np.ndarray, nu: float, max_t: float) -> list[tuple[float, np.ndarray]]:
    steps = int(round(max_t/DT))
    out = [(0.0, z.copy())]
    for n in range(1, steps+1):
        z = rk4_step(z, nu)
        if n % SAMPLE_EVERY == 0 or n == steps:
            out.append((n*DT, z.copy()))
    return out


def run() -> dict:
    rows = []
    pair_count = 0
    for nu_index, nu in enumerate(NU_VALUES):
        for k in CUTOFFS:
            for seed in SEEDS:
                a0, b0 = initial_pair(k, seed + 1000*nu_index)
                # Enforce the defining fiber equality numerically.
                low_gap = spectral_norm((a0-b0)*low_mask(k))
                if low_gap > 1e-11:
                    raise RuntimeError(f"low-mode fiber mismatch: {low_gap}")
                ta, tb = integrate(a0, nu, max(HORIZONS)), integrate(b0, nu, max(HORIZONS))
                pair_count += 1
                initial_a, initial_b = observables(a0), observables(b0)
                scalar_names = ("enstrophy", "band_enstrophy_1_3", "band_enstrophy_4_8")
                fixed_scales = {
                    name: max(0.5*(initial_a[name]+initial_b[name]), 1e-10)
                    for name in scalar_names
                }
                for horizon in HORIZONS:
                    obs_diffs = {name: [] for name in ("full_state_l2", *scalar_names)}
                    last_a = None
                    scale_history = []
                    for (time_a, za), (time_b, zb) in zip(ta, tb):
                        if time_a > horizon + 1e-12:
                            break
                        oa, ob = observables(za), observables(zb)
                        obs_diffs["full_state_l2"].append(
                            spectral_norm(za-zb) /
                            max(spectral_norm(a0), spectral_norm(b0), 1e-10))
                        for name in scalar_names:
                            obs_diffs[name].append(
                                abs(oa[name]-ob[name]) / fixed_scales[name])
                        last_a = za
                        scale_history.append(dissipation_proxies(za, k))
                    maxima = {name: max(vals) for name, vals in obs_diffs.items()}
                    scale_metrics = dissipation_proxies(last_a, k)
                    scale_metrics["max_observed_high_mode_energy_fraction"] = max(
                        item["high_mode_energy_fraction"] for item in scale_history)
                    scale_metrics["max_observed_high_mode_enstrophy_fraction"] = max(
                        item["high_mode_enstrophy_fraction"] for item in scale_history)
                    rows.append({
                        "nu": nu, "T": horizon, "K": k, "seed": seed,
                        "low_fiber_gap": low_gap,
                        **{f"D_sample_{name}": value for name, value in maxima.items()},
                        **scale_metrics,
                    })
    summaries = []
    for nu in NU_VALUES:
        for horizon in HORIZONS:
            subset = [r for r in rows if r["nu"] == nu and r["T"] == horizon]
            for observable in ("full_state_l2", "enstrophy",
                               "band_enstrophy_1_3", "band_enstrophy_4_8"):
                for tol in TOLERANCES:
                    by_k = []
                    for k in CUTOFFS:
                        vals = [r[f"D_sample_{observable}"] for r in subset if r["K"] == k]
                        by_k.append((k, max(vals)))
                    qualifying = [k for k, d in by_k if d <= tol]
                    empirical_cutoff = min(qualifying) if qualifying else None
                    summaries.append({
                        "nu": nu, "T": horizon, "observable": observable,
                        "tolerance": tol,
                        "empirical_sample_cutoff": empirical_cutoff,
                        "no_sampled_cutoff_qualifies": empirical_cutoff is None,
                        "sampled_max_by_cutoff": [
                            {"K": k, "D_sample": d} for k, d in by_k],
                        "interpretation": (
                            "sampled maximum is a lower bound on the true fiber supremum; "
                            "qualification is not a certificate"
                        ),
                    })
    # Phase B uses fresh seeds and varied unresolved-mode geometries.
    candidate_cutoffs = {
        nu: sorted({item["empirical_sample_cutoff"] for item in summaries
                    if item["nu"] == nu and item["empirical_sample_cutoff"] is not None})
        for nu in NU_VALUES
    }
    validation_rows = []
    validation_pair_count = 0
    for nu_index, nu in enumerate(NU_VALUES):
        for k in candidate_cutoffs[nu]:
            for style_index, style in enumerate(("gaussian", "single_shell", "sparse")):
                for seed in (101, 202, 303):
                    a0, b0 = initial_pair(k, seed + 10000*nu_index + 100*style_index, style)
                    low_gap = spectral_norm((a0-b0)*low_mask(k))
                    ta = integrate(a0, nu, max(HORIZONS))
                    tb = integrate(b0, nu, max(HORIZONS))
                    validation_pair_count += 1
                    ia, ib = observables(a0), observables(b0)
                    scalar_names = ("enstrophy", "band_enstrophy_1_3", "band_enstrophy_4_8")
                    scales = {name: max(0.5*(ia[name]+ib[name]), 1e-10) for name in scalar_names}
                    for horizon in HORIZONS:
                        diffs = {name: [] for name in ("full_state_l2", *scalar_names)}
                        last_a = None
                        scale_history = []
                        for (time_a, za), (_, zb) in zip(ta, tb):
                            if time_a > horizon + 1e-12:
                                break
                            oa, ob = observables(za), observables(zb)
                            diffs["full_state_l2"].append(
                                spectral_norm(za-zb)/max(spectral_norm(a0), spectral_norm(b0), 1e-10))
                            for name in scalar_names:
                                diffs[name].append(abs(oa[name]-ob[name])/scales[name])
                            last_a = za
                            scale_history.append(dissipation_proxies(za, k))
                        scale_metrics = dissipation_proxies(last_a, k)
                        scale_metrics["max_observed_high_mode_energy_fraction"] = max(
                            item["high_mode_energy_fraction"] for item in scale_history)
                        scale_metrics["max_observed_high_mode_enstrophy_fraction"] = max(
                            item["high_mode_enstrophy_fraction"] for item in scale_history)
                        validation_rows.append({
                            "nu": nu, "T": horizon, "K": k, "seed": seed,
                            "tail_style": style, "low_fiber_gap": low_gap,
                            **{f"D_validation_{name}": max(vals) for name, vals in diffs.items()},
                            **scale_metrics,
                        })
    for summary in summaries:
        k = summary["empirical_sample_cutoff"]
        if k is None:
            summary["phase_b_validation"] = "NOT_RUN_NO_DISCOVERY_CUTOFF"
            continue
        candidates = [r for r in validation_rows
                      if r["nu"] == summary["nu"] and r["T"] == summary["T"] and r["K"] == k]
        key = f"D_validation_{summary['observable']}"
        maximum = max((r[key] for r in candidates), default=None)
        summary["phase_b_max_validation"] = maximum
        summary["phase_b_violates_tolerance"] = (
            maximum > summary["tolerance"] if maximum is not None else None)
        summary["phase_b_validation"] = "FRESH_SEEDS_AND_THREE_TAIL_GEOMETRIES"
    return {
        "experiment": "NS2D-T03-E20",
        "classification": "FINITE_DIMENSIONAL_EMPIRICAL_FIBER_DIAGNOSTIC",
        "model": "2D periodic forced vorticity Fourier-Galerkin; strict 2/3 rectangular dealiasing",
        "configuration": {
            "N": N, "nu_values": list(NU_VALUES), "horizons": list(HORIZONS),
            "cutoffs": list(CUTOFFS), "tolerances": list(TOLERANCES),
            "seeds": list(SEEDS), "dt": DT, "sample_every_steps": SAMPLE_EVERY,
            "force_amplitude": FORCE,
        },
        "observable_metric": (
            "full-state distance is the normalized L2 norm of the difference field; "
            "scalar observable differences use fixed pair-specific scales computed at t=0"
        ),
        "initial_pair_contract": (
            "each pair shares all Fourier coefficients with |k|<=K; "
            "independent high-mode tails are separately normalized to equal L2 amplitude"
        ),
        "admissible_set": (
            "finite-dimensional Galerkin states generated by the declared paired "
            "initialization protocol; not the global attractor"
        ),
        "pair_count_phase_a": pair_count,
        "phase_a_rows": rows,
        "phase_b_pair_count": validation_pair_count,
        "phase_b_rows": validation_rows,
        "candidate_cutoffs_by_nu": {str(k): v for k, v in candidate_cutoffs.items()},
        "summaries": summaries,
        "dissipation_scale_note": (
            "k99_energy_spectrum and k99_enstrophy_spectrum are separate finite-grid "
            "spectral concentration diagnostics; high-mode energy/enstrophy fractions "
            "are measured relative to the tested cutoff. None is a theorem-level scale."
        ),
        "claim_boundary": (
            "No continuum/global-attractor certificate. Sampled maxima cannot upper-bound "
            "the all-pairs fiber supremum. A sampled pair exceeding tolerance refutes "
            "that cutoff for the tested pair; passing samples does not certify it."
        ),
    }


def main() -> None:
    result = run()
    out = Path("results/raw")
    out.mkdir(parents=True, exist_ok=True)
    path = out / "NS2D-T03-E20.json"
    payload = json.dumps(result, indent=2, sort_keys=True) + "\n"
    path.write_text(payload, encoding="utf-8")
    digest = hashlib.sha256(payload.encode()).hexdigest()
    path.with_suffix(".json.sha256").write_text(f"{digest}  {path.name}\n")
    summary_path = out / "NS2D-T03-E20-summary.csv"
    import csv
    with summary_path.open("w", newline="", encoding="utf-8") as f:
        # Phase-B validation adds fields after the summary rows are first created.
        # Build a stable union so DictWriter accepts every emitted summary key.
        fieldnames = list(dict.fromkeys(
            key for row in result["summaries"] for key in row
        ))
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(result["summaries"])
    print(json.dumps({
        "experiment": result["experiment"],
        "phase_a_pairs": result["pair_count_phase_a"],
        "phase_b_pairs": result["phase_b_pair_count"],
        "summary_rows": len(result["summaries"]), "sha256": digest,
        "raw_output": str(path),
    }, indent=2))


if __name__ == "__main__":
    main()
