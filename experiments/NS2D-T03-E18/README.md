# NS2D-T03-E18 — Enstrophy-bound sharpness study

## Question

Does a derived finite-horizon enstrophy estimate have useful sharpness in a forced
2D periodic Fourier–Galerkin model when initial states share retained low modes
but differ in unresolved high modes?

## Scope and claim boundary

This is a finite-dimensional, dealiased Fourier–Galerkin experiment. Initial
pairs are admissible divergence-free vorticity states in the Galerkin phase
space, but are **not certified to lie on the continuum global attractor**.
Empirical trajectory bounds and ratios are not rigorous attractor constants.
The experiment cannot establish a continuum theorem, Fourier injectivity on
the global attractor, or blow-up.

The experiment reports actual enstrophy ambiguity, unresolved-tail size,
low-mode equality, spectral separation, and timestep refinement. No fitted
empirical constant is presented as a proof.

## Numerical protocol

- Domain: `[0, 2π]^2`; grid: `N=48`.
- Viscosity `ν=0.1`; forcing amplitude `F=0.02`; horizon `T=1`.
- Forcing is the curl of the Kolmogorov body force represented by the supplied
  vorticity forcing `-F cos(y)`; the laminar reference is `ω=-(F/ν)cos(y)`.
- Strict componentwise two-thirds Fourier mask (the boundary |k_i|=N/3 is excluded to avoid the endpoint alias); zero mean; classical RK4.
- Main timestep: `dt=0.0025`; one selected pair is repeated at `dt/2`.
- Retained radial cutoffs: `m∈{1,2,3}`; unresolved-tail targets:
  `{0.002,0.005,0.01,0.02}`.
- Two independent deterministic Gaussian tails per case are projected onto
  admissible high modes and normalized to the same prescribed vorticity L2
  norm. The common laminar base supplies identical low modes.
- Total: 12 pairs / 24 initial states.

The equalized tail norms make the initial enstrophy difference zero up to
roundoff (orthogonality of disjoint Fourier supports and equal tail norms).
The diagnostic question is whether nonlinear evolution generates a
nonzero future enstrophy ambiguity, and how that ambiguity compares with
the unresolved-tail size.

## Reproduction

```bash
python experiments/NS2D-T03-E18/run_experiment.py
pytest
```

The runner uses NumPy only and writes:
- `results/raw/NS2D-T03-E18.json`
- `results/raw/NS2D-T03-E18.json.sha256`

The JSON records every pair, the selected trajectory, timestep refinement,
configuration, and claim boundary. GitHub Actions executes the experiment and
archives both raw output and its SHA-256 sidecar.

## Interpretation discipline

A small observed ambiguity over this finite horizon is not a proof that the
retained modes determine enstrophy on the continuum attractor. A large ratio
does not establish failure of an attractor-uniform estimate. Report the actual
finite-sample values, numerical convergence diagnostics, and limitations
without fitting or promoting a sample maximum to a theorem constant.
