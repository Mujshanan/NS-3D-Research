# RIPS-E21-B — preregistered sparse-observation and coupling study

**Status:** protocol frozen before the E21-B confirmatory run. E21-A is exploratory and is not used as confirmatory evidence.

## 1. Question

For pairs of distinct vorticity fields that agree at the initial sparse sensors, do (a) later sensor discrepancies and (b) unresolved-to-retained nonlinear coupling predict failure of finite-horizon predictive sufficiency?

The experiment is finite-dimensional, forced, periodic 2D vorticity Fourier–Galerkin Navier–Stokes. It does not test a continuum theorem.

## 2. Primary predictive-sufficiency test

- State grid: N=48, strict rectangular two-thirds dealiasing.
- Observation: fixed 16-point 4x4 point-vorticity sensor array.
- Baseline sensor coordinates: x=(1,13,25,37), y=(3,15,27,39), with Cartesian-product sensor locations.
- Horizon: T=0.8.
- Primary observable: the 16-component vorticity sensor vector, with Euclidean RMS distance.
- Fixed normalization: the RMS of the common base-state vorticity at t=0, computed once per pair and held fixed for all times.
- Initial fibre condition: normalized sensor mismatch <= 1e-10 (construction tolerance remains separately reported).

**Predeclared tolerance:** epsilon_sensor = 0.01 in this fixed normalization.

For each pair report
  D_sensor = max_{0 <= t <= 0.8} RMS(sensor(u1(t))-sensor(u2(t))) / base_RMS.

A pair is a *sampled violation* if D_sensor > 0.01. A pair not violating is only a sampled pass; it does not certify the all-pairs fibre supremum.

The 0.01 threshold is a declared study discrimination threshold, not a physically calibrated engineering tolerance and not a value inferred from E21-A. E21-A remains a pilot and is excluded from the confirmatory sample.

## 3. Secondary diagnostics (not additional pass criteria)

Report normalized full-state vorticity L2 separation and relative enstrophy separation. These describe hidden-state divergence but are not the primary observable certificate: the observer only receives the sensor vector.

## 4. RIPS spectral coupling diagnostic

The point-sensor projection is not an orthogonal Fourier projection. Therefore do not identify its nullspace with a spectral tail. As a companion diagnostic, introduce an explicitly separate radial Fourier split at K=8:

- P_8 retains modes with |k| <= 8.
- Q_8 = I-P_8.
- N(z) = -FFT(u(z) dot grad(z)), using the same dealiased velocity and vorticity convention as the solver.
- C_8(z) = P_8[N(z)-N(P_8 z)].

C_8 is the nonlinear influence of the discarded spectral component on the retained nonlinear tendency, including retained–discarded and discarded–discarded interactions. Linear viscosity and the fixed forcing are excluded because they are diagonal/additive and do not create this cross-scale nonlinear coupling.

Report:
  c_8(t) = ||C_8(z(t))||_2 / (||P_8 N(z(t))||_2 + 1e-12),
  J_8(T) = integral_0^T ||C_8(z(t))||_2 dt / (integral_0^T ||P_8 N(z(t))||_2 dt + 1e-12).

Compute these separately for both members of each pair; report pairwise maximum and time-integrated values. These are coupling diagnostics, not a priori error bounds. In particular, small instantaneous coupling does not alone imply small accumulated prediction error.

## 5. Confirmatory sample and numerical checks

Use fresh deterministic seeds 101, 202, 303 for each of the two perturbation levels (10%, 20%) and each viscosity (0.10, 0.05): 12 confirmatory pairs. Keep the base-state and nullspace construction unchanged from E21-A.

For numerical sensitivity, rerun a predeclared subset (seed 101, both viscosities, both amplitudes) with dt halved from 0.005 to 0.0025 and sample interval halved from 0.01 to 0.005. Compare primary D_sensor and J_8(T). Report relative changes; do not silently replace the baseline values.

For geometry sensitivity, use a second sensor layout fixed here before execution: x=(5,17,29,41), y=(7,19,31,43), again taking their Cartesian product. This is a periodic translation of the baseline array by four grid cells in each coordinate. Repeat the same 12-pair protocol and report both layouts separately; do not pool them.

## 6. Analysis plan

- Publish all 24 pair-level outcomes (12 per sensor layout), not only aggregates.
- Report violation count and exact pair identifiers for each layout.
- Report the association between J_8(T) and D_sensor descriptively (scatter/correlation); with 12 pairs per layout this is exploratory, not a validated predictor.
- Compare baseline and timestep-refined outcomes.
- Compare the two sensor layouts without claiming generality beyond those layouts.
- Preserve raw JSON, CSV, SHA-256, code commit, environment, and CI run identifiers.

## 7. Claim boundaries

A single pair with D_sensor > epsilon_sensor is a finite-dimensional sampled counterexample for that pair, observation operator, metric, horizon, and tolerance. A sampled pass is not an all-pairs certificate. The spectral coupling index is not interchangeable with the point-sensor fibre defect and does not establish causality or a universal bound. No continuum, global-attractor, posterior-calibration, 3D regularity, or blow-up conclusion follows.

## 8. Relation to the vortex-core FBD

The spectral coupling budget and a spatial core–annulus traction budget instantiate a common *open-subsystem* question: does the retained subsystem's evolution depend on degrees of freedom outside its boundary? They are distinct decompositions and distinct fluxes. The present E21-B study tests the spectral version only. A separate spatial FBD calculation is required before asserting a quantitative correspondence.
