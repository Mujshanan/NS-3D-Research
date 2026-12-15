# Research ledger

Last updated: 2026-12-14

## Evidence-status vocabulary
- **HISTORICAL_REPORTED** — stated in prior notes, but original execution artifacts are not available here.
- **NEW_ANALYTICAL_RECONSTRUCTION** — re-derived or encoded in this repository; not a numerical reproduction.
- **REPRODUCED** — independently rerun with inputs, code, environment, outputs, and validation checks retained.
- **PARTIALLY_REPRODUCED** — only a documented subset has been rerun.
- **NOT_REPRODUCED** — attempted and did not match.
- **UNRECOVERED** — prior artifacts or conventions are unavailable.
- **NEW_RESULT** — result first obtained in this repository.

## Historical experiment inventory

| Experiment | Historical report | Current repository status |
|---|---|---|
| NS3D-T01 | Eight-way Fourier triad partition; grids 8, 10, 12; seeds 17, 29; cutoffs 1.5, 2.5, 3.5; 4/4 unit tests; 12/12 physical-space comparisons; max discrepancy (2.740863092043355×10^-16). | HISTORICAL_REPORTED; original source and raw outputs UNRECOVERED. A separate new deterministic reconstruction passed CI (18 comparisons; max discrepancy 3.17e-12); see execution record below. |
| NS3D-T02 | (E1=9), (D2=46), (P(θ)=-2 sin θ); canonical phase values 0, -2, 0; reported (8^3) physical-space check gave -2 at (π/2). | NEW_RESULT: an explicit independent Fourier realization reproduces the invariants and phase law; independent 8^3 physical-space quadrature agrees to 4.45e-16. Original historical source convention remains UNRECOVERED. |
| NS3D-T03 | Open question: whether equal initial eight-pathway vectors can yield different stretching derivatives or future stretching. Historical E15 was last recorded running. | OPEN; a generic finite-sample predictive-diameter/enrichment diagnostic is implemented and tested; no recovered E15 result or PDE counterexample is claimed |
| NS3D-T04 | Four matched-enstrophy geometries and proposed stretching-first diagnostics. | Historical summary only; raw arrays/scripts UNRECOVERED |

## NS3D-T01 — new deterministic reconstruction protocol

- **Classification:** NEW_RESULT; implementation and 18-case execution passed CI.
- **Field:** seeded complex Gaussian coefficients projected onto k-perp on all nonzero integer wavevectors in [-2,2]^3; normalized; Hermitian negative modes.
- **Triad definition:** P = sum over ordered (k,p,q) with k+p+q=0 of ω_k · S_p ω_q.
- **Eight-way labels:** slots (ω_k, S_p, ω_q); L iff |wavevector| < cutoff, H otherwise.
- **Configuration:** seeds 17,29; cutoffs 1.5,2.5,3.5; grid sizes 8,10,12; 18 total physical-space comparisons.
- **Independent check:** physical-space evaluator samples u and ∇u, forms curl and symmetric gradient, then averages ω·Sω; it does not call the spectral partition evaluator.
- **Aliasing condition:** with componentwise support K=2, cubic products have componentwise frequencies bounded by 3K=6; N>6 excludes nonzero multiples of N. N=8,10,12 are safe; N=6 is rejected at the Nyquist boundary.
- **Executed evidence:** Actions run #17 passed (28 tests); max spectral/physical discrepancy 3.169020601490047e-12; max divergence residual 3.907985046680551e-14; max partition-sum residual 3.367978261572297e-12. Raw JSON SHA-256: acc427d4d3404b11b30d0eb703d40faa6a4316f0f388432e16d39f4405d8ccd5; artifact ID 16791738079.
- **Claim boundary:** this finite deterministic matrix does not recover the historical numerical matrix or prove a continuum result.

## NS3D-T02 — coefficient-level reconstruction

### Explicit field

Use the 2π-periodic cube and
`u(x)=Σ_k U_k exp(i k·x)`, with Hermitian negative modes. Positive-mode coefficients:
- k=(1,0,0): U_k(θ)=e^(iθ)(0,1,0)
- k=(0,1,1): U_k=(1,0,0)
- k=(-1,-1,-1): U_k=(1,-1,0)

Every mode is divergence-free. The three positive modes have squared vorticity amplitudes 1, 2, 6 and squared wavenumbers 1, 2, 3. Thus E1=9 and D2=46. The ordered Fourier convolution gives P(θ)=-2 sin θ.

### Executed reconstruction

- Classification: NEW_RESULT — explicit coefficient-level realization; not claimed to recover the old script.
- Code commit: 71ee48f87156318e6ea9e3ee21a5afed131b848d.
- GitHub Actions run #11: successful; pytest 13 passed; numerical reconstruction step succeeded; raw artifact uploaded.
- Runtime: Python 3.11.18, NumPy 2.4.6.
- Physical-space quadrature: 8×8×8 periodic grid.
- Tested phases: 0, π/7, π/2, π.
- E1=9 and D2=46 at every phase.
- At π/2, spectral P=-2.0 and physical P=-2.0000000000000004.
- Maximum spectral/physical absolute discrepancy: 4.440892098500626e-16.
- Maximum divergence and reality residuals: exactly 0.0 in the recorded run.
- Raw output: results/raw/NS3D-T02-reconstruction.json.
- Raw output SHA-256: ee08e15eada9205c4a81f3e8d2a31251aea738cde2d8205000f287c6bbf8f7fb.
- Source hashes are embedded in the raw JSON. GitHub Actions artifact: NS3D-T02-reconstruction (artifact ID 16791976412; expiry 2027-03-14).

### Claim boundary

This new realization independently demonstrates, within this explicitly defined finite-dimensional divergence-free Fourier class, that (E1,D2)=(9,46) does not determine instantaneous stretching. It reproduces the historical mathematical statement and reported 8^3 physical-space value, but does not establish that the original historical code used these exact coefficients. The original Deepnote script and coefficient convention remain UNRECOVERED. No continuum regularity, future-time predictive sufficiency, or blow-up conclusion follows.

## Baseline audit — 2026-12-14

- Repository: https://github.com/Mujshanan/NS-3D-Research
- Default branch: main; visibility: public.
- Baseline commit: e62fb2bc3ea37fd9a5f8b621f2e5e3f1706e9c66.
- T02 reconstruction and evidence commit: 35edfac458488e4bdd7c034dfc930085f8f47ee5.
- Initial structure included project instructions, package metadata, T02 module and runner, tests, research ledger, and GitHub Actions pytest workflow.
- Baseline CI run #3 passed packaging and the original analytical regression tests only.

## Provenance rule

Never overwrite a historical report with a new value. Add a dated reconstruction entry with source commit, configuration, environment, raw output path, and SHA-256 hashes. A new analytical unit test does not upgrade a historical numerical result to REPRODUCED.

### NS3D-T01 — executed new reconstruction

- **Classification:** NEW_RESULT for the explicitly defined finite Fourier family; historical source and raw outputs remain UNRECOVERED.
- **Implementation commit:** 1da14e56463c8f633bee0bdfad6440ccba4f74d3; closure-lookup optimization: 25621b22f0322d61622c748a4e4e0060d9f71cfc.
- **Latest verification:** GitHub Actions run #20 passed: https://github.com/Mujshanan/NS-3D-Research/actions/runs/49355736339; 34 repository tests passed.
- **Runtime:** Python 3.11.18; NumPy 2.4.6; pytest 9.2.0.
- **Matrix:** 2 seeds × 3 cutoffs × 3 grid sizes = 18 independent physical-space comparisons.
- **Latest maximum spectral/physical discrepancy:** 3.595346242946107e-12.
- **Maximum divergence residual:** 3.907985046680551e-14.
- **Maximum partition-sum residual:** 3.808733895587185e-12.
- **Maximum velocity and gradient imaginary residuals:** 0.0 in the recorded run.
- **Aliasing check:** componentwise support K=2 gives 3K=6; N=8,10,12 are accepted and N=6 is rejected.
- **Raw output:** results/raw/NS3D-T01-reconstruction.json, archived as Actions artifact NS3D-T01-reconstruction (ID 16792456606; expires 2027-03-14).
- **Latest raw JSON SHA-256:** cdc5ab6fec193b8c9f05678e283336c762ce61c5adf8089b2fda5e64bee1a352.
- **Claim boundary:** these results establish finite-matrix partition completeness and agreement with an independently evaluated physical-space stretching integral for the new field family. They do not recover the historical T01 experiment, establish a general continuum aliasing theorem, or imply a regularity/blow-up result.

## NS3D-T03 — finite-sample predictive-sufficiency diagnostic

- **Implementation:** `src/ns3d/predictive_sufficiency.py`.
- **Tests:** `tests/test_predictive_sufficiency.py`; included in Actions run #20.
- **CI:** https://github.com/Mujshanan/NS-3D-Research/actions/runs/49355736339 — 34 tests passed across the repository.
- **Exact matching:** computes the maximum sampled future-observable separation over pairs with exactly equal representation rows; returns null diameter when no matched pair exists.
- **Approximate matching:** positive tolerance uses pairwise Euclidean neighborhoods and is explicitly not treated as an equivalence relation.
- **Enrichment:** verifies that appended features preserve the base coordinates and that the exact matched-pair set is a subset; this finite-data monotonicity check does not prove the selected enrichment meets a target error.
- **Historical E15:** still HISTORICAL_REPORTED / UNRECOVERED. The last recorded status was running; the original observation times, initial states, observable definitions, solver settings, and raw trajectories are missing.
- **Claim boundary:** the utility is not a Navier–Stokes solver, does not reconstruct E15, and does not prove a PDE predictive-sufficiency theorem.


## NS-3D-02 — independent triad partition and snapshot enstrophy diagnostics

- **Source provenance:** the implementation was supplied in conversation from the former Deepnote notebook and preserved at `recovery/NS-3D-02-independent-triad-partition.py`. Original Deepnote execution output and runtime metadata remain unrecovered.
- **New execution classification:** `NEW_INDEPENDENT_EXECUTION_OF_RECOVERED_SOURCE`; this is not an original Deepnote output.
- **Configuration:** N=24, KMAX=3, KC=1.5, seed=20261205, nu=0.1; 122 nonzero supported modes.
- **Physical/Fourier identity:** P_phys=1.7146801751722106e-5; P_triad=1.7146801751722356e-5; absolute discrepancy=2.507217523872729e-19.
- **Aggregation identities:** eight-to-six discrepancy=6.776263578034403e-21; six-to-four discrepancy=0.
- **Constraint/reality checks:** Hermitian residual=0; divergence residual=1.734723475976807e-18; imaginary residual=9.926167350636332e-22.
- **Snapshot diagnostics:** E1=0.03754658948089765; D2=0.5014746384046624; |P|/(nu D2)=0.00034192759590537014.
- **Raw output:** `results/raw/NS-3D-02-reconstruction.json`.
- **Tests:** `tests/test_ns3d_02_recovery.py` checks physical/Fourier agreement and the two aggregation identities. The source-level numerical checks were independently executed during reconstruction; CI for the final PR head must be confirmed separately.
- **Critical limitation:** the code does not evolve the field or compute dE1/dt. It therefore does not test the conditional enstrophy budget suggested by the experiment title; it only reports a one-time snapshot ratio. A budget test requires a specified evolution and a consistent time derivative.
- **Claim boundary:** one finite-dimensional seeded field and one cutoff; no universal pathway inequality, regularity criterion, or blow-up conclusion.


## NS-3D-03 — HHH budget cutoff and initial-field robustness

- **Classification:** NEW_FINITE_SAMPLE_DIAGNOSTIC. The run tests 24 independent seeded real Gaussian initial fields: three seeds for each of eight fixed (N, KMAX, KC) configurations.
- **Field construction:** real physical-space Gaussian samples; Fourier Leray projection; zero mean; spherical support 0<|k|<=KMAX. High modes satisfy |k|>KC. The aliasing guard N>3*KMAX is enforced for the cubic mean/triad identity.
- **Independent production check:** physical-space <omega·S omega> compared against the complete ordered Fourier triad sum for every field. Maximum absolute discrepancy: 1.0733601507606494e-17.
- **Coefficient definition:** for eta_2=0 only, C_required = nu^3 |P_HHH|/(E1_H^2 E1), with E1_H=0.5 sum_H |omega_hat|^2 and D2_H=sum_H |k|^2 |omega_hat|^2. No coefficient was fitted. Positive eta_2 values were not tested in this run.
- **Global sample maximum:** C_required=0.040967567359999575, attained in the (N=16, KMAX=2, KC=1.5) configuration. This configuration's three-seed range was 0.001641582321244721 to 0.040967567359999575, with median 0.019139613232387057.
- **Per-configuration sample ranges (min / median / max):**

| N | KMAX | KC | C_required range |
|---:|---:|---:|---:|
| 16 | 2 | 1.5 | 0.00164158 / 0.0191396 / 0.0409676 |
| 16 | 3 | 1.5 | 0.000089686 / 0.000164784 / 0.000231647 |
| 24 | 3 | 1.5 | 0.0000622806 / 0.000306536 / 0.00123164 |
| 24 | 4 | 2.5 | 0.00000301318 / 0.00000965102 / 0.0000849156 |
| 32 | 4 | 1.5 | 0.000275980 / 0.000683786 / 0.000963040 |
| 32 | 4 | 2.5 | 0.000100386 / 0.000358479 / 0.000461283 |
| 32 | 5 | 2.5 | 0.0000118436 / 0.0000661847 / 0.0000910258 |
| 32 | 5 | 3.5 | 0.0000113796 / 0.0000179824 / 0.0000406041 |

- **Execution:** GitHub Actions run #53 passed on commit c1d539948df23d373f507cc178167415fcd20bac; 38 pytest tests passed. The NS-3D-03 runner and raw JSON archive steps both succeeded. Run: https://github.com/Mujshanan/NS-3D-Research/actions/runs/49358123466
- **Raw output:** results/raw/NS-3D-03-hh-budget.json; SHA-256 b4da6a73e2d3c637d7b305cc580e37298450093c1fc2c9979d4b779db8c03ba5. Actions artifact ID 16793946048.

### Interpretation / claim boundary

The full physical/Fourier identity closes to roundoff for all 24 fields. The required coefficient varies materially across cutoffs/resolutions and, especially, across initial fields at fixed configuration. In the lowest-band configuration (16,2,1.5), the three values span a factor of about 25. This is a warning that the normalized HHH term can be sensitive to the initial field and to small E1_H denominators; it is not evidence for a stable universal coefficient.

This run evaluates eta_2=0 only. It does not select or prove an eta_2, establish a uniform C_HH, or prove the proposed inequality beyond the tautological sample-wise threshold calculation. More fields, amplitude/shape stratification, and a prespecified nonzero eta_2 study are needed before drawing stronger conclusions. No continuum regularity, blow-up, or global-regularity claim follows.


## NS3D-T04-E01 — exact inviscid swirl–stretch Euler benchmark

- **Classification:** `EXACT_CONTINUUM_EULER_BENCHMARK`. This is an analytical continuum solution with a numerical residual implementation; it is not a Galerkin turbulence experiment.
- **Velocity:** (u_r=-ar/2), (u_\theta=\Omega e^{at}r), (u_z=az), with (a>0).
- **Exact vorticity and stretching:** (\omega=2\Omega e^{at}e_z), (D_t\omega=a\omega=(\omega\cdot\nabla)u), and (\omega\cdot(\omega\cdot\nabla)u=a|\omega|^2).
- **Pressure:** (p=\rho\Omega^2e^{2at}r^2/2-\rho a^2r^2/8-\rho a^2z^2/2+C(t)).
- **Particle path:** (r=r_0e^{-at/2}), (z=z_0e^{at}); particle-following (u_\theta^2/r=\Omega^2r_0e^{3at/2}). At fixed Eulerian radius (r_0), the field value is (\Omega^2r_0e^{2at}). Evaluating at the particle's current radius gives the same instantaneous value, as it must.
- **Implementation:** `experiments/NS3D-T04-E01/run_verification.py`; tests: `tests/test_ns3d_t04_e01.py`; protocol: `experiments/NS3D-T04-E01/README.md`.
- **Checks encoded:** cylindrical divergence; radial, azimuthal, and axial Euler momentum residuals against the pressure gradient; material vorticity transport versus stretching; enstrophy-production identity; particle trajectory and fixed-radius comparison.
- **Raw output:** `results/raw/NS3D-T04-E01.json`, with SHA-256 sidecar; GitHub Actions archives both.
- **Verification status:** implementation committed to the recovery branch; CI result pending. Do not describe the numerical runner as passed until the exact head commit's workflow is successful.
- **Claim boundary:** the exact field is smooth for every finite time. No viscosity, turbulence, Galerkin truncation, finite-time singularity, or general 3D regularity conclusion is involved.


## NS2D-T03-E20 — finite-horizon observable cutoff matrix

- **Classification:** `FINITE_DIMENSIONAL_EMPIRICAL_FIBER_DIAGNOSTIC`; implementation and CI execution status must be read from the exact branch-head workflow.
- **Model:** forced 2D periodic vorticity Fourier–Galerkin system, N=48, strict rectangular 2/3 dealiasing, RK4 with dt=0.005.
- **Matrix:** viscosities 0.20, 0.10, 0.05, 0.025; horizons 0.2, 0.4, 0.8, 1.6; cutoffs K=1,...,8; tolerances 0.05, 0.10, 0.20; seeds 11, 23, 37.
- **Fiber construction:** for each (nu,K,seed), the two initial fields share every retained Fourier coefficient at |k|<=K; independent high-mode tails are normalized to equal initial L2 amplitude. Low-mode mismatch is checked numerically.
- **Observables:** normalized full-state vorticity L2 distance (the norm of the difference field, not the difference of field norms), enstrophy, and two spectral-band enstrophies. Scalar metrics use fixed pair-specific normalization scales computed at t=0.
- **Output:** per-pair/per-horizon sampled maxima, empirical qualifying cutoff for each tolerance, 99%-cumulative vorticity-spectrum wavenumber, and a dimensional energy-dissipation proxy. Raw JSON, SHA-256 sidecar, and summary CSV are archived by Actions.
- **Interpretation:** the sampled maximum is a lower bound on the true all-pairs fiber supremum. A sampled violating pair refutes that cutoff for the tested pair; a passing sample does not certify the supremum. No qualifying K through 8 is right-censored, not proof that the true cutoff is infinite.
- **Scale caveat:** the energy-dissipation proxy is not asserted to be the Kolmogorov wavenumber or the 2D enstrophy-cascade scale. Resolution/timestep refinement and a 2D-appropriate cascade scale remain follow-up work.
- **Claim boundary:** no continuum/global-attractor certificate, asymptotic determining-modes theorem, viscosity-uniform estimate, or blow-up conclusion.


### NS2D-T03-E20 — revised specification and two-phase protocol (2026-12-14)

- **Definition:** finite-horizon observable determining cutoff conditional on a predeclared admissible set, observable metric/normalization, horizon, and tolerance. Exact extended limits are ordered: first T→∞ at fixed epsilon, then epsilon↓0. Both exist as extended limits by monotonicity and may be infinite.
- **Relation to prior literature:** no convergence to Cheskidov–Dai–Kavlie (2018) is claimed. Their solution-dependent, time-dependent determining wavenumber is controlled in time average on the weak global attractor; E20 is a fixed-cutoff, worst-case pairwise finite-horizon observable diagnostic. Cheskidov–Peng (arXiv 2024; published 2026) is the updated time-averaged comparison target.
- **Phase A:** deterministic discovery seeds 11, 23, 37; paired states agree exactly below K; Gaussian unresolved tails have equal prescribed L2 amplitude.
- **Phase B:** fresh seeds 101, 202, 303 and three tail geometries (Gaussian, shell-concentrated, sparse) are evaluated at candidate cutoffs discovered in Phase A. Violations are counterexamples within the tested family; passing samples do not certify the all-pairs supremum.
- **Admissible set:** generated finite-dimensional Galerkin paired initial states, not the global attractor.
- **Observable metric:** full-state distance is the normalized L2 norm of the difference vorticity field. Scalar enstrophy and band-enstrophy differences use fixed pair-specific scales from t=0.
- **2D scale diagnostics:** 99%-cumulative energy-spectrum and enstrophy-spectrum wavenumbers; maximum-over-horizon high-mode energy and enstrophy fractions relative to K; endpoint spectra also report the 99%-cumulative energy/enstrophy wavenumbers. No 3D Kolmogorov wavenumber is used.
- **Monotonicity caveat:** exact D is monotone under nested projections. Since current sampled ensembles are independently generated for each K, empirical maxima need not be monotone; a nested-pair design is required for a strict empirical consistency check.
- **Claim boundary:** finite-dimensional empirical diagnostic only; no upper bound on the all-pairs supremum, continuum/global-attractor certificate, asymptotic determining-modes theorem, viscosity-uniform estimate, or blow-up conclusion.
- **Implementation:** `experiments/NS2D-T03-E20/run_experiment.py`; tests: `tests/test_ns2d_t03_e20.py`; protocol: `experiments/NS2D-T03-E20/README.md`. Exact-head Actions verification remains to be checked.


---

## Verification addendum — 2026-12-14

### NS2D-T03-E20 — exact-head execution verified

- **Commit:** 58cfcac8da14c0e8d18f40d50fa779eb4bcce190.
- **GitHub Actions run:** 49371752870; job 151946155566 completed successfully.
- **Pytest:** passed.
- **Execution:** Phase A generated 96 paired initial conditions; Phase B generated 117 fresh-seed/tail-geometry pairs; 192 summary rows were written.
- **Archiving:** JSON, SHA-256 sidecar, and summary CSV uploaded as artifact NS2D-T03-E20-finite-horizon-cutoff (artifact ID 16799371955; ZIP SHA-256 120e199141b199860b45884c50978d94c303e25f3f18075a452d3247650ee92d).
- **Interpretation:** this verifies implementation execution and artifact upload only. The finite-sample maxima remain lower bounds on the all-pairs fibre supremum; passing Phase B samples do not certify predictive sufficiency.

### NS2D-T04-E01 — sparse-observation fibre non-uniqueness

- **Classification:** FINITE_DIMENSIONAL_OBSERVATION_FIBRE_DIAGNOSTIC.
- **Question:** can two distinct dealiased vorticity states have identical initial readings at a fixed sparse sensor array and subsequently develop different states or sensor readings under the same 2D Galerkin dynamics?
- **Construction:** a real trigonometric basis spans the retained dealiased modes. An SVD of the 16-sensor evaluation matrix identifies its row space. Independent coefficient vectors are projected onto the numerical nullspace, producing distinct equal-RMS perturbations that vanish at every sensor. Both are added to the same base state.
- **Matrix:** N=48; viscosities 0.10 and 0.05; horizon 0.8; seeds 11, 23, 37; perturbation amplitudes 10% and 20% of base RMS; 12 pairs.
- **Metrics:** normalized full-state vorticity separation, normalized separation at the same sensors over time, and relative enstrophy separation.
- **Tests:** sensor-matrix rank/nullity, initial sensor equality, nontrivial hidden-state separation, de-aliasing/zero mean, and short-trajectory metric generation.
- **Outputs:** raw JSON, SHA-256 sidecar, and summary CSV; workflow archives all three.
- **Claim boundary:** this tests one fixed sparse observation operator and a finite set of generated pairs. A future-separation witness refutes predictive sufficiency for that tested pair/operator/horizon/tolerance; passing pairs do not establish an all-pairs upper bound. No continuum, global-attractor, posterior-calibration, or 3D regularity claim follows.
- **Verification status:** implementation and CI execution are pending the exact branch-head workflow result. Do not report numerical findings until the run completes and its outputs are inspected.


## RIPS-E21-G — discrete tangent/adjoint pilot (2026-12-15)

- **Branch:** `research/rips-e21g-discrete-tangent-adjoint`; base: `research/rips-e21f-phase-specific-fibres`.
- **Implementation commit at pilot:** `57ad84cd1627974d415f7a4ba5a39f0355c14cd8`.
- **Components:** exact tangent of the actual RK4 stages; RHS adjoint and reverse-mode RK4 adjoint; point-sensor adjoint; phase-specific initial nullspace projection; matrix-free (BB^T); fully reorthogonalized Lanczos largest-eigenvalue estimate.
- **Validation:** RHS JVP versus central differences; multi-step RK4 tangent versus nonlinear-map central differences; RHS and one-/multi-step RK4 transpose identities; directional-gradient finite differences; sensor sampling adjoint; nullspace projector idempotence and observation-null residual; matrix-free Gramian compared with an explicitly assembled 16×16 sensor-space matrix.
- **Pilot configuration:** (N=48), (
u=0.10), (T=0.8), (dt=0.005), 160 steps; 4×4 sensors at phase ((0,7)); seed 111, perturbation level 0.10.
- **Observation fibre:** rank 16, nullity 944; normalized initial sensor mismatch (3.82\times10^{-16}).
- **Restricted largest singular value:** (sigma_{\max}=5.5235548715); Gramian eigenvalue (30.5096584189); Lanczos residual (1.08\times10^{-7}), converged in 15 iterations.
- **Finite-pair comparison:** initial normalized full-state gap 0.139295; tangent-predicted terminal sensor RMS 0.01905538; nonlinear terminal sensor RMS 0.01906015; relative difference (2.5047\times10^{-4}).
- **CI:** [run 49461062491](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49461062491), success; E21-G tests, pilot, and artifact upload passed.
- **Artifact:** `RIPS-E21-G-pilot`, ID 16842641151; ZIP SHA-256 `a722f20efeed6fdd34c96cdb44e1c204da7bb666d8ab71dbda3f901518012196`.
- **Raw JSON SHA-256:** `203f48c2200e68ba79bc7cfde2387707ce1d6dfa06a3a902592063d0beb0ef71`.

**Interpretation boundary:** one finite-dimensional phase, one initial pair, one baseline trajectory, and one finite horizon. The sensitivity is local and first-order. The finite-pair agreement is not a uniform nonlinear remainder bound. No continuum observability theorem, all-pairs fibre bound, or universal sensor-switching law follows. Next: a preregistered stratified subset across phases and sensor densities, with residual and finite-difference checks retained per case.


### E21-G six-case phase/density audit — verified

- **Execution:** [GitHub Actions run 49463398654](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49463398654), success on commit `2eb4f6b37e0d31933381b667c9e21b54eefacd66`. The E21-G tangent tests, pilot, six-case audit, JSON/CSV serialization checks, and uploads all passed.
- **Artifact:** `RIPS-E21-G-stratified`, ID `16843173214`; ZIP SHA-256 `94d977a07087b207c3c4c36d145618cd1ccc39a11c9e4d2c8eaacb9a47a3713c`.
- **Raw JSON SHA-256:** `d36c85c336aaf1081d83f7c0d1d0a5797e09d5856125ecbfdc6949a81a363560`; strict JSON parsing and sidecar digest check passed.
- **Six cases:** two phase offsets at each of 4×4, 8×8, and 16×16 sensor grids; fixed `nu=0.10`, seed 111, amplitude 0.10, horizon 0.8, timestep 0.005.
- **Fibre residual:** maximum normalized initial sensor mismatch (4.9723\times10^{-16}).
- **Lanczos:** 6/6 converged; maximum eigen-residual (1.0478\times10^{-6}), under the configured relative criterion (10^{-7}\times|\lambda_{\max}|).
- **Restricted sensitivity values:** 4×4: 5.65927, 5.52501; 8×8: 4.37021, 4.37123; 16×16: 3.63478, 3.63428.
- **Finite-pair tangent/nonlinear agreement:** maximum relative discrepancy 0.0011074 (0.1107%).
- **Serialization repair:** JSON now ends with a real newline; CSV nested sensitivity objects are flattened into columns. Workflow assertions check the six-case cardinality, Lanczos convergence, JSON parse, and CSV schema.

**Interpretation boundary:** the decreasing normalized sensitivity across these three densities is a descriptive six-case observation, not a general monotonic density law. There are only two phases per density, and each phase uses a newly constructed pair. The comparisons do not isolate a causal phase effect. One viscosity, one seed, and one amplitude are represented.

### E21-G expanded phase/spectral audit — implementation and protocol

- **Runner:** `experiments/RIPS-E21-G/run_phase_spectral.py`.
- **Design:** nine deterministic phase offsets per density, three densities, 27 cases total; fixed viscosity/seed/amplitude and the same horizon/timestep as the six-case audit.
- **Spectral descriptors:** for each of the two phase-conditioned perturbations and their difference, record physical RMS, RMS relative to baseline, energy-weighted radial spectral centroid, and fraction of Fourier energy above (|k|\ge N/6) on the 2/3-dealiased support.
- **Numerical checks:** retain each case's initial fibre mismatch, Lanczos convergence/residual, and finite-pair tangent/nonlinear discrepancy. Workflow validates JSON/CSV structure and spectral fraction bounds before upload.
- **Current status:** implementation is committed; expanded audit workflow is running/pending inspection. Do not report its 27-case findings until the exact-head run succeeds and the artifact, JSON sidecar, and rows are inspected.
- **Claim boundary:** spectral centroids and high-band fractions describe the generated perturbations. They do not alone identify a causal mechanism for sensitivity changes, nor prove a density law, probabilistic statement, all-pairs bound, or continuum observability theorem.
