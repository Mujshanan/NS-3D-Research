# RIPS-E21-F — preregistered phase-specific observation-fibre audit

**Status:** frozen before E21-F perturbation generation and numerical execution. E21-A through E21-E are not modified.

## 1. Question

E21-E showed that translating the sensor lattice usually destroys the initial indistinguishability of the E21-C pair family. E21-F asks the correct phase-conditioned question: for each sensor density and phase, can two distinct states in that *same observation operator's fibre* develop a finite-horizon sensor separation?

## 2. Frozen model and pair strata

- Forced periodic 2D vorticity Fourier–Galerkin model, N=48, strict rectangular two-thirds dealiasing, RK4.
- T=0.8, baseline dt=0.005, sample interval 0.01 (81 saved times).
- Viscosities 0.10 and 0.05; seeds 111, 222, 333, 444, 555, 666; perturbation levels 10% and 20%.
- Reuse the E21-C base-state construction exactly.
- The 24 combinations of viscosity, seed and perturbation level are *pair-template strata*. For each phase, independently generate two perturbations in that phase's observation nullspace. The actual state pair therefore differs between phases; do not describe phase outcomes as repeated observations of identical states.
- Source E21-C commit: `891daa6367100bcfd648a578908bd5c01249fbcf`.
- E21-E phase enumeration is reused without changing its offsets.

## 3. Observation operators and full phase coverage

For each m in {4,8,16}, let s=48/m. Enumerate every (dx,dy) in {0,...,s-1}², with sensor coordinates x_i=(dx+i*s) mod 48 and y_j=(dy+j*s) mod 48.

- 4×4: 144 phases;
- 8×8: 36 phases;
- 16×16: 9 phases.

For each of the 189 layouts and each of the 24 pair-template strata, construct a separate pair. Total: 4,536 phase-conditioned pairs.

## 4. Exact fibre construction and verification

Use the real Fourier basis and observation matrix A_phase from E21-C. Compute an SVD and numerical rowspace with the frozen relative rank tolerance 1e-12. Project independent seeded Gaussian coefficient vectors onto ker(A_phase), synthesize real perturbation fields, and scale each to target RMS alpha times the fixed base-state RMS, alpha in {0.10,0.20}.

The two perturbations use deterministic, distinct seed streams derived from the template seed and phase index. Add each to the same deterministic base state for that template. Apply the existing dealiasing and zero-mode convention.

Before integration, require:
- each perturbation's sensor residual is within 1e-10 times max(target RMS,1);
- normalized pairwise initial sensor RMS mismatch is <=1e-10;
- normalized full-state gap is strictly positive;
- each generated pair is finite and has the declared sensor count and phase.

If any check fails, abort the run; do not silently discard or redraw a pair.

## 5. Primary endpoint

For the phase's own sensor set, report
`D_sensor=max_{0<=t<=0.8} RMS(S_phase(omega_1(t)-omega_2(t))) / RMS(omega_base(0))`.
Also report D0, maximum pointwise sensor gap, endpoint time, initial mismatch, full-state gap, numerical observation rank/nullity, and sampled-violation flag using the unchanged E21-C epsilon_sensor=0.01. D0 is reported separately to verify the fibre condition; the primary endpoint remains D_sensor.

## 6. Timestep refinement

Predeclare a deterministic subset: seed 111, both viscosities, both perturbation levels, and four phase offsets per density:
`(0,0), (floor(s/2),0), (0,floor(s/2)), (floor(s/2),floor(s/2))`, deduplicated.
This yields at most 48 refinement pairs. Reuse the exact same states and compare dt=0.0025/sample interval=0.005 against baseline. Do not select phases after seeing primary outcomes.

## 7. Analysis

Report results by sensor density and phase, with 24 template-stratum outcomes per phase. Also report per-template-stratum distributions across its phase-conditioned pairs, clearly noting that the underlying perturbations and states differ across phases. Report initial-fibre verification maxima, D_sensor distributions, violation counts, and timestep-refinement changes.

Do not pool phase-conditioned outcomes as 4,536 independent realizations. Do not claim that phase itself caused differences between outcomes, since the initial states differ by construction. No predictive model or post-hoc threshold.

## 8. Interpretation boundaries

This is a finite-dimensional, finite-horizon, phase-conditioned empirical audit for the declared 24 template strata and 189 regular periodic layouts. It is not an all-pairs fibre certificate, continuum sampling theorem, universal sensor-density law, or 3D Navier–Stokes conclusion. A sampled pass does not certify the full fibre supremum.

## 9. Reproducibility

Emit JSON, 4,536-row pair-phase CSV, SHA-256 sidecar, refinement CSV and CI run identifier. CI must test phase cardinalities, nullspace residual and initial mismatch before running the full experiment.
