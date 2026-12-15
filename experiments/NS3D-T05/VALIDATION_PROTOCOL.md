# NS3D-T05 — repository reproduction and residual-audit protocol

**Status (2026-12-15): protocol only; no new PDE run performed in this session.**

The data-analysis runtime passed a small availability probe. That probe establishes only that code execution can start; it does not establish that the historical solver, exact run configuration, raw trajectories, or environment are available. A scoped GitHub code search for the NS3D-T05 solver/RK4/pseudospectral implementation returned no matching source files. The experiment README and research ledger explicitly state that the solver source, complete arrays, environment lock, and hashed output bundle have not yet been committed. Therefore a repository reproduction cannot yet be honestly initiated from controlled inputs.

## Gate 0 — freeze the computational contract

Before any production run, commit:
- solver source and tests;
- a machine-readable configuration for each phase and resolution;
- dependency lock and Python/platform metadata;
- deterministic initial-condition construction;
- output schema and checkpoint/restart format;
- independent audit implementation that does not call solver-internal pressure or residual routines.

The configuration must identify the grid convention, Fourier normalization, dealiasing mask, Nyquist treatment, pressure sign convention, RK4 stage convention, time step, snapshot times, and all quadrature/interpolation rules.

## Gate 1 — reproduce N=48

Run theta=0 and theta=pi/2 from identical solver/configuration commits. Preserve Fourier state and archived velocity/pressure snapshots in float64 (complex128 for Fourier coefficients). Record:
- initial and time-dependent energy, enstrophy, cubic moment;
- maximum divergence and pressure-Poisson residual at every archived state;
- RK4 step count and exact snapshot times;
- CKN quadrature metadata and raw centerwise values;
- source, config, environment, and output SHA-256 hashes.

A matching summary table without raw arrays and hashes is not reproduction evidence.

## Gate 2 — independent pressure reconstruction

For each archived velocity state, independently form
`Delta p = -sum_{i,j} (partial_i u_j)(partial_j u_i)`,
with periodic zero-mean gauge `mean(p)=0`. Compute the pressure using a separately implemented spectral Poisson solve. Compare solver and reconstructed pressure only after fixing the same gauge.

Report at least:
- `||Delta p + sum_ij (d_i u_j)(d_j u_i)||_2` and an appropriately scaled relative residual;
- `||p_solver - p_independent||_2 / max(||p_independent||_2, scale_floor)`;
- mean-pressure residual and spectral reality residual;
- residuals over all saved times, not only the final state.

Also verify the local ball mean subtraction independently for each center and time. Do not use float32 snapshots for a stringent double-precision audit.

## Gate 3 — divergence and momentum audit

Evaluate `||div u||_2` and `||div u||_infinity` at each saved state.

For the momentum equation, evaluate
`R = partial_t u + (u dot grad)u + grad p - nu Delta u`.
Use a temporal derivative/reconstruction independent of the production RK4 stage data (for example, a documented centered difference on a sufficiently dense archive, with endpoint treatment stated). Report absolute and normalized L2/L-infinity residuals, spectral truncation conventions, and timewise maxima. A residual computed using the same stage expression as the solver is not an independent audit.

## Gate 4 — sequential N=64 comparison

Only after N=48 passes the agreed reproduction and audit gates:
1. run theta=0;
2. archive and verify its outputs;
3. release memory/checkpoint cleanly;
4. run theta=pi/2 with the same settings;
5. retain float64 outputs or deterministic recomputation capability.

The proposed target remains N=64, nu=0.1, T=0.25, dt=0.0005, save_every=4 (126 snapshots including endpoints), subject to a committed configuration and a memory preflight. Do not silently change dt or snapshot cadence to make the run fit.

## Gate 5 — CKN and uncertainty

Compute
`C(r,x0,t0)=r^-2 int_{t0-r^2}^{t0} int_{B_r(x0)} |u|^3 dx dt`
and
`D(r,x0,t0)=r^-2 int_{t0-r^2}^{t0} int_{B_r(x0)} |p-(p)_{B_r(x0)}(t)|^(3/2) dx dt`.

Keep local pressure means center- and time-specific. Retain centerwise values, not only maxima. Separate:
- spatial discretization/dealiasing error;
- temporal integration error;
- pressure reconstruction error;
- ball quadrature and boundary-mask error;
- center-search/interpolation error.

Compare N=48 and N=64 with identical physical parameters and compatible quadrature. A maximum over grid or sampled centers is a sampled maximum, never a continuous-center supremum without a certified enclosure.

## Evidence labels and claim boundary

Use the repository ledger vocabulary:
- **HISTORICAL_REPORTED** for prior-session values whose source artifacts are unavailable;
- **PARTIALLY_REPRODUCED** only for a clearly identified subset independently rerun;
- **REPRODUCED** only when inputs, code, environment, outputs, hashes, and independent checks are retained.

The existing N=24–48 values remain historical research-session evidence. The present protocol is a new documentation artifact, not a numerical result. Phase-conditioned finite-scale diagnostic differences do not establish different regularity classes, singularity, blow-up, or any resolution of the Navier–Stokes existence and smoothness problem.
