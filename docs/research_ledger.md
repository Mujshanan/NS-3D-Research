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


## NS2D-T03-E18 — finite-horizon enstrophy-bound sharpness

- **Classification:** NEW_FINITE_DIMENSIONAL_DIAGNOSTIC; execution evidence pending CI at the time this entry was authored.
- **Question:** for forced 2D periodic Fourier–Galerkin dynamics, how much future enstrophy ambiguity can arise from two admissible initial states with identical retained low modes but different unresolved high-mode tails?
- **Protocol:** N=48; ν=0.1; forcing amplitude F=0.02; T=1; classical RK4 with dt=0.0025; componentwise two-thirds mask; radial low-mode cutoffs m=1,2,3; equalized high-tail vorticity L2 targets 0.002, 0.005, 0.01, 0.02; two deterministic independent tails per configuration; 12 pairs total. One selected pair is repeated at dt/2.
- **Important design fact:** the two high-mode tails are independently drawn but normalized to the same L2 norm. Since their Fourier supports are disjoint from the shared low-mode base, their initial enstrophies are equal up to roundoff. The main diagnostic is therefore the future enstrophy separation generated by evolution, not an imposed initial enstrophy gap.
- **Recorded observables:** initial low-mode gap, each unresolved-tail norm, initial/final/maximum enstrophy gap, maximum gap divided by the sum of initial tail norms, spectral band separation, Hermitian residuals, and selected-pair timestep refinement.
- **Implementation:** `experiments/NS2D-T03-E18/run_experiment.py`; protocol: `experiments/NS2D-T03-E18/README.md`; tests: `tests/test_ns2d_t03_e18.py`.
- **Raw output target:** `results/raw/NS2D-T03-E18.json` and SHA-256 sidecar, generated and archived by GitHub Actions.
- **Claim boundary:** initial pairs are Galerkin-admissible but are not certified to lie on the continuum global attractor. Finite-horizon sample ratios are not rigorous attractor constants. This experiment cannot establish the continuum theorem, Fourier injectivity on the global attractor, or blow-up. No fitted empirical constant is promoted to a proof.


### NS2D-T03-E18 — executed finite-horizon sharpness diagnostic

- **Execution classification:** NEW_RESULT for the specified finite-dimensional 2D Fourier–Galerkin model; not an attractor result.
- **Verified source commit:** `9fb43192366858517338e4f2285d3a79b8cf428e`.
- **CI:** GitHub Actions run #86 passed on that commit; 45 pytest tests passed in 10.97 s, and all experiment execution/archive steps succeeded. Run: https://github.com/Mujshanan/NS-3D-Research/actions/runs/49361375048
- **Raw output:** `results/raw/NS2D-T03-E18.json`; SHA-256 `ec164821e85cbf9ac7c18fe822df6265f94a46d4f7709c40b1b04553a24f61dd`. Actions artifact: `NS2D-T03-E18-enstrophy-sharpness`, ID `16794192957` (expires 2027-03-14).
- **Matrix:** 12 pairs (3 low-mode cutoffs × 4 equalized tail levels), 24 initial states. All initial low-mode gaps were exactly 0. The maximum initial enstrophy gap was 8.131516293641283e-20. Tail norms ranged from 0.002 to 0.02 and were equal within each pair to floating-point precision.
- **Future ambiguity:** across all 12 pairs, maximum-in-time enstrophy gaps ranged from 2.3375322814139176e-08 to 5.659584562148776e-06; the maximum occurred for m=1 and tail target 0.02. Final-time gaps ranged from 2.148727642869963e-09 to 1.0861927717666101e-06.
- **Tail quotient:** `max_enstrophy_gap/(tail_A+tail_B)` ranged from 5.843830703534795e-06 to 1.4148961405371943e-04. This is a finite-sample, dimensionful diagnostic quotient, not a dimensionless or universal constant and not the right-hand side of a proved estimate.
- **Spectral and reality checks:** `lambda_high_min-lambda_low_max=1` in all configurations. Maximum Hermitian residual across all initial states was 1.831026719408895e-15.
- **Timestep refinement:** for the selected m=2, tail=0.02 pair, final gap was 6.012160689511277e-07 at dt=0.0025 and 6.012160689503355e-07 at dt=0.00125; relative change 1.3176420339241206e-12.
- **Interpretation:** the initial pairs have the same low modes and equal tail norms, so their initial enstrophies coincide up to roundoff. Nonlinear evolution produces a small but nonzero finite-horizon enstrophy ambiguity. The selected timestep refinement is strongly consistent for this one pair. The observed magnitudes are not evidence of attractor-uniform sharpness or a rigorous finite-horizon constant.
- **Important comparison gap:** the experiment records the ambiguity and a tail-size quotient, but does not yet evaluate the exact derived finite-horizon estimate side-by-side. A sharpness verdict requires implementing that estimate's precise right-hand side and assumptions for each pair; the tail quotient must not be substituted for it.
- **Claim boundary:** initial states are Galerkin-admissible but not certified to lie on the continuum global attractor. This does not establish the continuum theorem, Fourier injectivity on the global attractor, or blow-up.
