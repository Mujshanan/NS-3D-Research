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
- configuration validation.

These tests are unit-level implementation checks. The pressure test is not an independent production-vs-audit comparison, and the short run is not an N=48 or N=64 experiment.

## Not yet implemented or claimed

- No historical N=48 reproduction.
- No independent pressure, divergence, or momentum audit over archived trajectories.
- No CKN ball integration, center search, or uncertainty enclosure.
- No N=64 production run.
- No raw trajectory artifact or solver environment lock.

The next engineering gate is a separately implemented audit path and a small end-to-end run with archived configuration, precision metadata, output hashes, and residuals. Only then should the N=48 reproduction gate be attempted. The historical table remains **HISTORICAL_REPORTED / PARTIALLY_REPRODUCED**.

This is a finite-resolution numerical diagnostic project. It makes no claim about different regularity classes, singularity, blow-up, or solving the 3D Navier–Stokes existence and smoothness problem.
