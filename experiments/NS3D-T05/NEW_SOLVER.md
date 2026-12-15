# NS3D-T05 — new solver reconstruction

**Implementation status:** first solver-core milestone; not a historical reproduction.

This branch adds a new, explicit Fourier-pseudospectral reconstruction because the original research-session solver source and raw trajectories have not been recovered. The new implementation must not be represented as the code that generated the historical N=24–48 tables.

## Implemented

- Periodic domain \([0,2\pi)^3\), with Fourier state retained as complex128.
- Initial field
  \[
  u_0=1.5\cos(z)e_1+
  [2\cos(x+\alpha)+0.5\cos(2x+\theta+2\alpha)]e_2+
  3\cos(y+\beta)e_3.
  \]
- Translation-quotient phase \(\theta=\gamma-2\alpha\).
- Componentwise two-thirds spectral truncation.
- Leray-projected nonlinear term and classical RK4.
- Zero-mean pressure reconstruction from the dealiased periodic Poisson source.
- A separate array-based audit module in `src/ns3d/t05_audit.py`, which does not import the solver and independently reconstructs pressure, divergence, and a centered/one-sided second-order time-differenced momentum residual from float64 snapshots (including memmap-backed trajectories).
- Energy, enstrophy, cubic moment, and divergence diagnostics.

The initial analytic invariants are \(E=7.75\), \(\Omega=8.125\), and
\(M=1.5\cos\theta\). The implementation is in
`src/ns3d/t05_solver.py`.

## Tests

`tests/test_t05_solver.py` checks:
- the three initial invariants at canonical phases;
- invariance under changes of translation gauge parameters \(\alpha,\beta\);
- the initial-state dealiased pressure-Poisson consistency relation;
- divergence control over a short RK4 run;
- configuration validation;
- independent audit pressure recovery on a manufactured periodic field;
- independent trajectory audit on an exact decaying-shear solution, including the expected finite-difference residual scale;
- rejection of nonuniform snapshot times.

These are unit-level implementation checks. They validate the audit path on manufactured data, not on an NS3D-T05 production trajectory. The short RK4 run is not an N=48 or N=64 experiment.

## Not yet implemented or claimed

- No historical N=48 reproduction.
- No independent pressure, divergence, or momentum audit over archived T05 trajectories (the audit implementation exists, but no T05 archive exists yet).
- No CKN ball integration, center search, or uncertainty enclosure.
- No N=64 production run.
- No raw trajectory artifact or solver environment lock.

The independent audit path is implemented and unit-tested. `experiments/NS3D-T05/run_smoke_audit.py` now runs both phases at N=12 over a short horizon, compares production pressure with the separately reconstructed pressure, evaluates independent divergence/pressure/momentum residuals, and writes float64 velocity arrays plus a hash-bound JSON report. GitHub Actions runs this smoke test and uploads its outputs. This is only an integration smoke test; it does not validate the target-resolution dynamics. The next gate is to review the archived smoke artifact and then prepare the N=48 reconstruction run. The historical table remains **HISTORICAL_REPORTED / PARTIALLY_REPRODUCED**.

This is a finite-resolution numerical diagnostic project. It makes no claim about different regularity classes, singularity, blow-up, or solving the 3D Navier–Stokes existence and smoothness problem.
