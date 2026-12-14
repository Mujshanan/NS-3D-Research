# NS2D-T03-E20 — Finite-horizon observable cutoff study

## Objective

Estimate, on a finite 2D periodic Fourier–Galerkin model, the smallest cutoff
whose **sampled** fiber discrepancies remain below pre-declared tolerances
over a finite horizon. Compare the resulting empirical cutoffs across
viscosity, horizon, and observable.

## Model and protocol

- Grid: N=48; strict rectangular 2/3 dealiasing (`|kx|<N/3`,
  `|ky|<N/3`).
- Viscosities: 0.20, 0.10, 0.05, 0.025.
- Horizons: 0.2, 0.4, 0.8, 1.6.
- Cutoffs: K=1,...,8; tolerances: 0.05, 0.10, 0.20.
- Three deterministic seeds per (nu,K).
- Each pair shares every retained Fourier coefficient at `|k|<=K`.
  Independent high-mode tails are normalized to equal initial L2 amplitude.
- The same paired trajectories are evaluated at all four horizons.
- Observables: full-state vorticity L2 distance, enstrophy, and two spectral-band
  enstrophies. The full-state metric is the norm of the difference field,
  normalized by the larger initial field norm; scalar metrics use fixed
  pair-specific scales computed at t=0. Scalar observable differences are normalized by the larger
  instantaneous magnitude to make tolerances dimensionless.

The solver is a dealiased Fourier–Galerkin vorticity equation with a
Kolmogorov-type forcing and RK4 time stepping. Time-step refinement and
resolution convergence are not yet included in this first matrix.

## Interpretation of the empirical cutoff

For each (nu,T,K,H), the runner computes the maximum observed separation
over the sampled pairs and times. This is a **lower bound** on the true
all-pairs fiber supremum. Therefore:

- A sampled pair exceeding epsilon disproves the certificate at that K
  within the tested admissible set.
- If every sampled pair remains below epsilon, the cutoff is only an
  empirical candidate. It is not a proof that the true supremum is below
  epsilon.
- If no tested cutoff qualifies, the result is right-censored at K=8;
  it does not establish that the true determining cutoff is infinite.

## Dissipation comparison

The output includes (i) the 99%-cumulative vorticity-spectrum wavenumber
and (ii) a dimensional energy-dissipation proxy. Neither is asserted to be
the Kolmogorov dissipation wavenumber or the 2D enstrophy-cascade scale.
A follow-up should add a scale definition appropriate to the 2D cascade,
plus grid and timestep refinement.

## Outputs

`results/raw/NS2D-T03-E20.json`, SHA-256 sidecar, and
`results/raw/NS2D-T03-E20-summary.csv`.

Run:

```bash
python experiments/NS2D-T03-E20/run_experiment.py
pytest tests/test_ns2d_t03_e20.py
```

## Claim boundary

Finite-dimensional empirical diagnostic only. The sampled maximum is not an
upper bound on the all-pairs fiber supremum. No continuum attractor,
determining-modes theorem, viscosity-uniform estimate, or blow-up conclusion
is established.
