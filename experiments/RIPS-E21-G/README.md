# RIPS-E21-G — adjoint characterization of phase-conditioned fibres

## Purpose

E21-G extends E21-F by measuring the linearized future sensor response to perturbations that are invisible to the initial sensor layout. It reuses the E21-F solver and preserves all E21-F source files and outputs.

## Model and discrete map

- Forced periodic 2D vorticity Fourier–Galerkin system.
- (N=48), strict rectangular 2/3 dealiasing.
- Classical RK4, with the E21-F baseline timestep.
- E21-F phase-specific sensor layouts and observation-nullspace construction.

Let (Phi_h) be one actual RK4 step. The tangent code differentiates every stage and computes (DPhi_h(x_n)v_n), not a separately discretized continuous-time variational equation.

For
[
A(x)=mathcal F{u_x(x)partial_xomega(x)+u_y(x)partial_yomega(x)},
]
the directional derivative is
[
DA(x)[v]=mathcal F{u_x(v)partial_xomega(x)+u_x(x)partial_xv
+u_y(v)partial_yomega(x)+u_y(x)partial_yv}.
]
The tangent RHS applies the same dealiasing and zero-mode projection as the primal RHS. The forcing derivative with respect to state is zero.

## Implemented components

1. Tangent RHS and exact stage-by-stage RK4 tangent propagation.
2. RHS adjoint under the Parseval inner product.
3. Reverse-mode adjoint of the actual RK4 computational graph.
4. Terminal sensor sampling adjoint.
5. Phase-specific initial observation-nullspace projector.
6. Matrix-free (BB^T) action for the restricted sensitivity operator.
7. Fully reorthogonalized Lanczos estimate of the largest restricted singular value.

The adjoint is not a continuous-time approximation. It reverses the same discrete RK4 graph used by the primal and tangent solvers.

## Validation gates

The tests compare:
- RHS tangent against central finite differences;
- multi-step RK4 tangent against central finite differences of the nonlinear RK4 map;
- RHS adjoint against the tangent transpose identity;
- one-step and multi-step discrete RK4 adjoints against tangent pairings and independent directional finite differences;
- sensor adjoint against the point-sampling pairing;
- phase-nullspace projection against initial sensor readings and idempotence;
- matrix-free restricted Gramian against an explicitly assembled small sensor-space matrix, including symmetry and positive-semidefiniteness.

The latest complete test run for the tangent/adjoint and matrix-free Lanczos implementation passed. The separate E21-G pilot workflow then executes the predeclared finite-horizon pilot and archives its JSON and SHA-256 sidecar.

## Fibre-restricted diagnostic

For layout (	heta), let (P_{ker H_	heta}) be the orthogonal projector onto the initial observation nullspace and (M_{T,0}=DPhi_h^n(x_0)) the discrete tangent propagator. Define
[
B_{	heta,T}=DH_	heta(x_T)M_{T,0}P_{ker H_	heta}.
]
The matrix-free sensor-space Gramian is
[
G_{	heta,T}=B_{	heta,T}B_{	heta,T}^{*}
=DH_	heta M_{T,0}P_{ker H_	heta}M_{T,0}^{*}
DH_	heta^{*}.
]
Its largest eigenvalue gives (sigma_{max}(B_{	heta,T})^2). The implementation estimates this eigenvalue without constructing the large state-space matrix.

The pilot additionally compares the tangent prediction for one finite-amplitude E21-F pair against its actual nonlinear terminal sensor separation. This is a single-pair diagnostic, not a uniform nonlinear error estimate.

## Claim boundary

E21-G is a finite-dimensional, finite-horizon numerical sensitivity diagnostic for the declared solver, sensor layout, initial state, and normalization. It does not establish a continuum observability theorem, an all-pairs fibre bound, or a universal sensor-switching law. No scientific conclusion should be drawn from the pilot until its archived output, convergence residual, and provenance are inspected.


## First pilot result — 2026-12-15

- **Execution:** GitHub Actions run [49461062491](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49461062491), successful. The E21-G-specific tests, pilot execution, and artifact upload all passed.
- **Commit:** `57ad84cd1627974d415f7a4ba5a39f0355c14cd8`.
- **Artifact:** `RIPS-E21-G-pilot`, artifact ID `16842641151`; ZIP SHA-256 `a722f20efeed6fdd34c96cdb44e1c204da7bb666d8ab71dbda3f901518012196`.
- **Raw JSON SHA-256:** `203f48c2200e68ba79bc7cfde2387707ce1d6dfa06a3a902592063d0beb0ef71`.
- **Configuration:** (N=48), (
u=0.10), (T=0.8), (dt=0.005), 160 RK4 steps; 4×4 sensor grid, phase ((0,7)), 16 sensors; seed 111, perturbation level 0.10.
- **Observation fibre:** rank 16, nullity 944; initial normalized sensor mismatch (3.82\times10^{-16}).
- **Restricted sensitivity:** (sigma_{\max}=5.5235548715); Gramian eigenvalue (30.5096584189); Lanczos residual (1.08\times10^{-7}), converged in 15 iterations.
- **Finite-pair check:** initial normalized full-state gap (0.139295); tangent-predicted terminal sensor RMS (0.01905538); nonlinear terminal sensor RMS (0.01906015); relative difference (2.5047\times10^{-4}) (about 0.025%).

### Interpretation

For this one phase-conditioned fibre and baseline trajectory, the discrete tangent/adjoint pipeline identifies a nonzero largest first-order terminal sensor response among initially invisible directions. For the selected finite-amplitude E21-F pair, the tangent prediction closely matches the nonlinear terminal sensor RMS.

This is a single finite-dimensional pilot. It does not show that the largest singular value is representative across phases, sensor densities, viscosities, or pair templates. The finite-pair agreement is not a uniform nonlinear remainder bound. The next experiment should replicate the diagnostic over a preregistered, stratified subset of E21-F phases and densities, while retaining per-case Lanczos residuals and independent finite-difference checks.


## Six-case stratified audit — completed 2026-12-15

- **Workflow:** [run 49463398654](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49463398654), success on commit `2eb4f6b37e0d31933381b667c9e21b54eefacd66`. Tangent tests, single-case pilot, six-case audit, strict JSON/CSV validation, and artifact uploads all passed.
- **Artifact:** `RIPS-E21-G-stratified`, ID `16843173214`; ZIP SHA-256 `94d977a07087b207c3c4c36d145618cd1ccc39a11c9e4d2c8eaacb9a47a3713c`.
- **Raw JSON SHA-256:** `d36c85c336aaf1081d83f7c0d1d0a5797e09d5856125ecbfdc6949a81a363560`. The JSON parsed successfully and its digest matched the sidecar. CSV contains flattened sensitivity columns.
- **Design:** two phases at each of 4×4, 8×8, and 16×16 sensor grids; fixed `nu=0.10`, seed 111, perturbation level 0.10, horizon 0.8, and `dt=0.005`.
- **Initial observation mismatch:** maximum (4.9723\times10^{-16}).
- **Lanczos:** all 6/6 cases converged. Maximum reported eigen-residual (1.0478\times10^{-6}); relative tolerance (10^{-7}) was applied against the estimated Gramian eigenvalue.
- **Restricted largest singular value:** 4×4: 5.65927 and 5.52501; 8×8: 4.37021 and 4.37123; 16×16: 3.63478 and 3.63428.
- **Finite-pair tangent/nonlinear comparison:** maximum relative difference 0.0011074 (0.1107%).

### Interpretation

The normalized restricted sensitivity estimates decrease across the three tested densities in this six-case sample. The two phase estimates are close for the 8×8 and 16×16 grids and differ more for the 4×4 grid. This is descriptive only: two phases per density, one viscosity, one seed, and one pair amplitude do not establish a density law or a causal phase effect. The phase-conditioned pair is regenerated for each layout, so the underlying state pair is not held fixed across phases.

## Expanded phase/spectral audit — implementation added, execution pending

The next runner, `run_phase_spectral.py`, expands to nine deterministic phase offsets for each density (27 cases total). It records, for each generated perturbation and their difference:

- physical RMS and RMS relative to the baseline;
- energy-weighted radial spectral centroid;
- high-mode energy fraction above the explicitly defined radial cutoff (|k|\ge N/6), evaluated on the solver's 2/3-dealiased support.

The audit also retains per-case Lanczos convergence/residual and finite-pair tangent/nonlinear discrepancy. Its workflow validates JSON parsing, all 27 rows, convergence flags, spectral bounds, and flattened CSV columns before artifact upload. These spectral descriptors are diagnostics of the generated perturbations; they do not by themselves establish why sensitivity varies with density.
