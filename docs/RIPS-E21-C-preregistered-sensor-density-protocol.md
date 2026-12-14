# RIPS-E21-C — preregistered sensor-density study

**Status:** Protocol specification only. Freeze this document before implementing or running the confirmatory experiment. E21-A remains exploratory; E21-B is a completed confirmatory sparse-observation study and is not pooled with E21-C.

## 1. Question and scope

For the same finite-dimensional forced periodic 2D vorticity Fourier–Galerkin model and the same family of initially sensor-indistinguishable state pairs, how does the sampled finite-horizon observation-fibre diameter change as the number of point sensors increases?

The primary question is observation resolution, not whether the spectral coupling diagnostic causes or predicts sensor divergence. E21-C is a finite-dimensional numerical study; it does not test a continuum theorem.

## 2. Frozen model and primary metric

Retain the E21-B numerical model and conventions:

- Fourier–Galerkin vorticity model on an \(N=48\) periodic grid.
- Strict rectangular two-thirds dealiasing and RK4.
- Horizon \(T=0.8\), baseline \(\Delta t=0.005\), sample interval \(0.01\).
- Viscosities \(\nu\in\{0.10,0.05\}\).
- Perturbation levels \(a\in\{0.10,0.20\}\), measured relative to the fixed base-state vorticity RMS.
- Initial pairs constructed by projecting two deterministic random perturbations into the nullspace of the point-sensor evaluation matrix for that layout.
- Initial normalized sensor mismatch must be at most \(10^{-10}\); report the actual mismatch and do not silently discard or repair a failed pair.

For each pair, use the fixed base-state RMS at \(t=0\) as the normalization for the entire trajectory:

\[
D_{\mathrm{sensor}}=
\max_{0\le t\le 0.8}
\frac{\operatorname{RMS}(S_m z_1(t)-S_m z_2(t))}
{\operatorname{RMS}(z_{\mathrm{base}}(0))}.
\]

The predeclared sampled-violation threshold remains
\(\epsilon_{\mathrm{sensor}}=0.01\). This is a study discrimination threshold, not a physically calibrated tolerance. A sampled pass is not an all-pairs certificate.

## 3. Sensor-density ladder and layouts

Use square Cartesian-product sensor arrays with \(m\times m\) sensors for

\[
m\in\{4,6,8,12,16\},
\qquad n_{\mathrm{sensors}}=m^2.
\]

All spacings divide the 48-point periodic grid. Let \(s_m=48/m\). Define two layouts for each density:

- **Layout A:** \(x_j=(1+j s_m)\bmod 48\), \(y_k=(3+k s_m)\bmod 48\).
- **Layout B:** translate both coordinate sets by \(d_m=\max(1,\operatorname{round}(s_m/3))\) grid cells, modulo 48.

The Cartesian product of the x and y coordinates defines the sensor set. For \(m=4\), these reproduce the E21-B baseline and translated layouts exactly. Report layouts separately at every density; do not pool them.

Before numerical integration, report the sensor evaluation matrix rank, nullity, smallest retained singular value, and condition information for every density/layout. If a matrix is rank deficient or numerically ill-conditioned under the frozen rank tolerance \(10^{-12}\sigma_{\max}\), report that fact; do not alter the layout after inspecting confirmatory outcomes.

## 4. Confirmatory sample

Use fresh seeds

\[
\{401,402,403,404,405,406,407,408\}.
\]

For each of the five densities, two layouts, two viscosities, two perturbation levels, and eight seeds, generate one pair. This gives:

- 5 sensor densities;
- 2 layouts;
- 4 viscosity/perturbation strata;
- 8 seeds per stratum;
- **320 baseline pairs (640 trajectories).**

Use the same seed, viscosity, and perturbation level across densities and layouts as a matched design. The base-state construction must be identical for matched cases; only the sensor operator and its induced nullspace projection may change. Preserve exact pair identifiers.

Do not add, remove, or replace seeds after viewing results. Any failed construction or integration remains in the audit trail with its failure reason.

## 5. Numerical refinement

For a predeclared subset, repeat the pair with seed 401 at every density, layout, viscosity, and perturbation level using \(\Delta t=0.0025\) and sample interval \(0.005\). This gives 40 refined pairs.

Report baseline and refined \(D_{\mathrm{sensor}}\), relative change, and whether the sampled-violation classification changes. Do not replace baseline outcomes with refined values.

## 6. Primary analysis

For each density and layout, report:

1. Number of sampled violations and passes.
2. Pair-level outcomes and exact identifiers.
3. Median, interquartile range, minimum, maximum, and empirical distribution of \(D_{\mathrm{sensor}}\).
4. Results separately within each viscosity/perturbation stratum.
5. Matched changes in \(D_{\mathrm{sensor}}\) as sensor density increases.
6. Rank, nullity, and conditioning of the sensor evaluation matrix.
7. Timestep-refinement comparisons.

Define an **empirical sampled resolution** only as the smallest tested \(m\) at which all 32 sampled pairs for a layout pass the threshold. If no tested density meets that criterion, report “not reached”. This is a descriptive property of this finite sample and is not a certified sensor threshold, an all-pairs statement, or an interpolation between tested densities.

Do not fit or report a universal power law, continuum limit, or monotonicity theorem from these five densities. If matched \(D_{\mathrm{sensor}}\) values are non-monotone, report them without smoothing or selective exclusion.

## 7. Secondary diagnostics

Retain full-state vorticity separation, relative enstrophy separation, and the E21-B spectral coupling diagnostic \(J_8\) as secondary descriptive quantities if the implementation can compute them without changing the solver.

E21-C is not powered or designed to validate \(J_8\) as a predictor. Do not use pooled correlation as evidence of prediction or causality. Any exploratory association must be reported separately by layout, density, and predeclared viscosity/perturbation strata, with the small sample size made explicit. A separate study with a held-out evaluation design is required for predictive claims.

## 8. Reproducibility and audit requirements

Archive:

- the exact protocol file and source commit;
- complete pair-level JSON and CSV, including failures;
- sensor coordinate lists, matrix ranks, singular-value diagnostics, and pair identifiers;
- baseline and refined outputs;
- environment/dependency information and CI run identifier;
- SHA-256 digests for raw JSON and CSV outputs.

Tests must cover sensor coordinate generation, periodic translation, sensor-matrix rank/nullity reporting, initial fibre mismatch, deterministic seed reproducibility, pair-count accounting, threshold classification, and timestep-refinement joins.

## 9. Claim boundaries

A sampled violation is a finite-dimensional sampled counterexample for that particular model, observation operator, metric, horizon, and tolerance. Sampled passes do not certify the all-pairs observation-fibre supremum. The empirical sampled resolution is not a universal or continuum resolution threshold.

No conclusion about continuum Navier–Stokes, global attractors, 3D regularity, blow-up, or causal/predictive sufficiency of \(J_8\) follows from E21-C.

## 10. Relationship to E21-B and the next coupling study

E21-B remains the confirmatory result for the 4x4 layouts: all 12 sampled pairs violated the declared tolerance in each layout, with the baseline and translated layouts analyzed separately. E21-C changes only the sensor-density question under a new, frozen sample.

The coupling-predictability question should be handled in a separate E21-D protocol with a larger independent sample, prespecified within-stratum analysis, and held-out evaluation. Do not combine that question with E21-C's primary sensor-resolution endpoint.
