# RIPS-E21-C — preregistered nested-observation resolution study

**Status:** frozen protocol, written after E21-B and before any E21-C numerical run. No E21-C outcomes have been observed when this protocol is committed.

## 1. Motivation and question

E21-B found sampled predictive-sufficiency violations for all 24 tested pairs at both 16-point layouts, using the fixed tolerance \(\epsilon_{sensor}=0.01\). It did not establish whether denser observations reduce the finite-horizon observation-fibre diameter.

E21-C asks:

> For the same initially sensor-indistinguishable state pairs, how does finite-horizon sensor separation change as a nested periodic point-observation grid is refined from 16 to 64 to 256 sensors?

The primary purpose is to isolate observation resolution. E21-C does **not** test whether the E21-B spectral coupling index is a predictor. The E21-B coupling association is treated as unresolved and is not a primary E21-C endpoint.

## 2. Frozen model and solver

- Forced periodic 2D vorticity Fourier–Galerkin model, \(N=48\).
- Strict rectangular two-thirds dealiasing, same velocity/vorticity convention and RK4 integrator as E20/E21-B.
- Horizon \(T=0.8\).
- Viscosities \(\nu\in\{0.10,0.05\}\).
- Perturbation levels \(\alpha\in\{0.10,0.20\}\), defined as perturbation RMS divided by the common base-state vorticity RMS.
- Fresh deterministic seeds: 111, 222, 333, 444, 555, 666.
- Baseline time step \(dt=0.005\); trajectory sample interval \(0.01\).

The solver, forcing, base-state construction, normalization convention, and nonlinear discretization are inherited from E21-B. Any necessary change must be documented as a protocol deviation before interpreting results.

## 3. Nested observation operators

Use Cartesian products of the following one-dimensional periodic grid indices in both coordinates:

| Resolution | Indices per coordinate | Sensor count |
|---|---|---:|
| 4 × 4 | (0, 12, 24, 36) | 16 |
| 8 × 8 | (0, 6, 12, 18, 24, 30, 36, 42) | 64 |
| 16 × 16 | (0, 3, 6, …, 45) | 256 |

The grids are exactly nested: every 4 × 4 sensor is in the 8 × 8 grid, and every 8 × 8 sensor is in the 16 × 16 grid. No translated layout is included; changing sensor geometry would confound the resolution comparison.

The point-observation operator is evaluated by sampling the physical vorticity field at the listed grid indices. Do not identify its nullspace with a Fourier tail.

## 4. Pair construction: common across resolutions

For each (viscosity, seed, perturbation level) combination:

1. Construct the common base state once, using the frozen E21-B base-state procedure.
2. Construct two distinct perturbation fields independently in the nullspace of the **densest 16 × 16 observation matrix** (using the same real Fourier basis and rank tolerance as E21-B).
3. Normalize each perturbation to the prescribed RMS level relative to the common base-state RMS.
4. Form the two initial states from the same base state plus their respective perturbations.
5. Verify the initial sensor mismatch is at most 1e-10 in the fixed base-state RMS normalization at all three nested observation grids. If any pair fails this construction check, abort that pair and record the failure; do not silently regenerate it with a different seed.

Because the grids are nested, a pair invisible at the 256-point grid should also be invisible at the 16- and 64-point grids. Crucially, **the exact same initial state pair is integrated once and evaluated by all three observation operators**. Do not generate separate perturbation pairs for each resolution.

This design removes a major between-pair confound from the E21-B-to-E21-C resolution comparison.

## 5. Primary endpoint and classification

For resolution \(m\in\{16,64,256\}\), define

\[
D_{sensor,m}=\max_{0\le t\le 0.8}
\frac{\operatorname{RMS}\big(S_m(\omega_1(t))-S_m(\omega_2(t))\big)}
{\operatorname{RMS}(\omega_{base}(0))}.
\]

The denominator is computed once per pair from the common base state at time zero and is held fixed for every time and every resolution.

The predeclared threshold remains \(\epsilon_{sensor}=0.01\), exactly as in E21-B. A pair-resolution outcome is a **sampled violation** if \(D_{sensor,m}>0.01\). A sampled pass is not an all-pairs certificate.

Also report, as a secondary descriptive endpoint, the maximum absolute pointwise sensor difference divided by the same base-state RMS. Do not replace the primary RMS endpoint after seeing results.

Report pair-level results and violation counts separately at 16, 64, and 256 sensors. Report paired changes in \(D_{sensor,m}\) across resolutions for each identical state pair. Do not assert strict monotonicity of the discrete RMS metric: although the grids are nested, the RMS normalization changes with sensor count and does not make pointwise RMS monotone by theorem.

## 6. Confirmatory sample and numerical refinement

The full baseline sample is:

- 6 seeds × 2 viscosities × 2 perturbation levels = **24 distinct state pairs**.
- Each state pair is evaluated at all 3 resolutions = **72 pair-resolution outcomes**.

For time-step refinement, rerun the predeclared seed-111 subset (both viscosities and both perturbation levels) at \(dt=0.0025\) and sample interval \(0.005\). This yields 4 refined state pairs, each evaluated at all 3 resolutions = **12 refined pair-resolution outcomes**.

Compare the primary endpoint at baseline and refined time steps for each identical pair and resolution. Report relative changes. Do not substitute refined values for baseline results.

## 7. Analysis plan

Publish:
- All 24 pair identifiers and their initial-state diagnostics.
- All 72 baseline pair-resolution outcomes.
- All 12 refined pair-resolution outcomes.
- Violation counts and exact pair IDs at each sensor resolution.
- Paired per-state changes from 16 → 64 and 64 → 256 sensors.
- Baseline/refined timestep comparisons.
- Initial sensor mismatch checks at all three grids.
- Solver, protocol, code commit, Python/NumPy environment, CI run ID, raw JSON/CSV, and SHA-256 digests.

Descriptive summaries may include median, range, and paired change distributions. Any inferential model must treat repeated resolutions of the same pair as repeated measures, not independent samples. With 24 state pairs, do not claim broad population generality.

## 8. Interpretation boundaries and decision rules

- If sampled violations persist at 256 sensors, report that the tested 256-point observation operator still fails the declared tolerance for those sampled pairs and this finite horizon.
- If sampled violations decline or disappear with resolution, report the observed paired resolution response. Do not infer an all-pairs threshold resolution.
- If any pair has a construction mismatch above tolerance, classify it as a construction failure and do not count it as a predictive-sufficiency violation.
- If timestep refinement materially changes classifications or primary endpoints, flag numerical sensitivity; do not describe the baseline result as numerically robust.
- No post hoc threshold changes, seed substitutions, or selective exclusion.
- No continuum predictive-sufficiency theorem, global-attractor result, posterior calibration, 3D regularity, or blow-up conclusion follows.

## 9. Relationship to E21-B and the spectral coupling question

E21-B remains the frozen 16-point two-layout confirmatory study. E21-C is a separate preregistered resolution study with a new pair family. Do not pool E21-A, E21-B, and E21-C as if they were one homogeneous sample.

E21-C does not test whether \(J_8\) predicts sensor divergence. A future coupling-prediction study must be separately preregistered, use held-out pairs/seeds, and account for viscosity, perturbation level, and repeated-measures structure.

## 10. Implementation acceptance checks before execution

The E21-C implementation must test that:
1. The three sensor index sets are correctly nested and have exactly 16, 64, and 256 unique points.
2. The same two initial states are used for all three resolutions for a given pair ID.
3. Perturbations lie in the densest-grid observation nullspace within the frozen tolerance.
4. Initial mismatch checks pass at all three grids.
5. Pair count is exactly 24 and pair-resolution count exactly 72 before refinement.
6. Refined pair count is exactly 4 and refined pair-resolution count exactly 12.
7. Every output row includes pair ID, viscosity, seed, perturbation level, sensor count, dt, sample interval, endpoint, and classification.
8. Re-running with the same environment and seeds reproduces the raw JSON digest.
