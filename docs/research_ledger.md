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


## NS3D-T05 — phase-fibre CKN diagnostic study (2026-12-15)

- **Research question:** whether finite-scale CKN cylinder diagnostics are determined by matched initial Fourier magnitudes, energy, and enstrophy, or retain dependence on a translation-quotient phase.
- **Initial family:** two x-directed harmonics in the e2 component, plus independent z/e1 and y/e3 modes; quotient phase theta = gamma - 2 alpha. The cubic invariant M=<u2^3>=(3 A^2 D/4) cos(theta) distinguishes the quotient phases.
- **Compared phases:** theta=0 and theta=pi/2. Parameters A=2, D=0.5, B=3, C=1.5, nu=0.1; E=7.75 and enstrophy=8.125 for both.
- **Reported numerical method:** periodic Fourier pseudospectral NS, two-thirds dealiasing, Leray projection, RK4; T=0.25, r=0.5.
- **Reported evidence:** N=24,32,40,48 sweep; N=48 dt halving; 4096-center scan; local sub-grid center refinement. At N=48 the locally refined C maxima were 34.5519178 vs 30.9676476 and D maxima 0.2819781 vs 0.2275061 for theta=0 vs pi/2.
- **Classification:** PARTIALLY_REPRODUCED / research-session numerical evidence. Full solver source, raw arrays, environment lock, and hashed output bundle are not yet committed here. This ledger entry is a faithful status record, not an independently rerun repository result.
- **Precision caveat:** the N=48 half-step snapshots stored velocity and pressure as float32; the evolved Fourier state was double precision. Those stored pressure arrays do not support a stringent independent double-precision pressure residual audit.
- **Not completed:** N=64; independent double-precision pressure audit; independent momentum residual audit; certified continuous-center supremum; uncertainty enclosure.
- **Claim boundary:** phase-conditioned differences are observed in this finite-resolution example. No different regularity classification, singularity, blow-up, or CMI conclusion follows.
- **Next:** reproduce N=48 in-repository; independently reconstruct pressure and evaluate divergence/momentum residuals; then run N=64 sequentially and quantify uncertainty. See [NS3D-T05 protocol](../experiments/NS3D-T05/README.md).


## NS3D-T05 — execution review and audit protocol (2026-12-15)

- A small data-analysis runtime probe succeeded. This verifies execution availability only, not the availability or reproducibility of the historical solver.
- A scoped GitHub code search for the NS3D-T05 pseudospectral/RK4 solver returned no matching implementation. The existing experiment record confirms that the full source, exact configuration, environment lock, and raw trajectory bundle are not yet archived.
- Consequently, no N=48 repository rerun, independent pressure reconstruction, momentum residual audit, or N=64 run was performed in this session.
- **New documentation artifact:** `experiments/NS3D-T05/VALIDATION_PROTOCOL.md` specifies explicit reproduction gates, float64/complex128 retention, independent pressure/divergence/momentum checks, sequential N=64 execution, CKN centerwise outputs, and uncertainty categories.
- **Classification:** documentation/protocol update only. Existing N=24–48 values remain HISTORICAL_REPORTED / PARTIALLY_REPRODUCED research-session evidence; this update is not a new numerical result and does not upgrade their status.
- **Next blocking input:** recover and commit the exact solver source, per-run configuration, environment lock, and original raw arrays (or explicitly approve a newly implemented solver as a new reconstruction, not a reproduction of the historical run).
- **Claim boundary:** no regularity theorem, different regularity classification, singularity, blow-up, or CMI conclusion is claimed.


## NS3D-T05 — new solver-core reconstruction (2026-12-15)

- **Classification:** NEW_ANALYTICAL_RECONSTRUCTION / implementation milestone; not a recovery of the historical solver and not a reproduced PDE experiment.
- Added `src/ns3d/t05_solver.py`: complex128 Fourier state, componentwise two-thirds truncation, Leray projection, classical RK4, initial-condition construction, energy/enstrophy/cubic-moment/divergence diagnostics, and zero-mean pressure reconstruction from the dealiased Poisson source.
- Added `tests/test_t05_solver.py`: 8 parametrized/unit checks covering initial invariants, translation-gauge invariance, initial pressure-Poisson consistency, short-run divergence control, and configuration validation. Local test execution: 8 passed.
- Added `experiments/NS3D-T05/NEW_SOLVER.md` and `reconstruction_config.json`. The latter is explicitly marked CONFIGURATION_ONLY_NOT_EXECUTED and specifies N=48/N=64 as planned resolutions.
- **GitHub Actions:** run [#295](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49516119205) passed on solver-code commit `dda546ecd80d18c8e34dd47e5d20f7a5aeb272ea`: 42 repository tests passed, and the existing T02/T01 reconstruction-and-artifact steps succeeded. The later ledger-only commit does not alter solver code. This CI run did not execute T05 at N=48 or N=64.
- **Not established:** independent pressure audit, independent momentum residual, CKN integration, uncertainty bounds, N=48 reproduction, N=64 run, or GitHub Actions pass. The current pressure check is a solver-level consistency test, not an independent audit implementation.
- **Next gate:** add a separately coded audit path and archive a small end-to-end run with source/config/environment/output hashes before attempting N=48. Do not upgrade historical results to REPRODUCED.
- **Claim boundary:** finite-dimensional numerical diagnostics only; no regularity theorem, different regularity classification, singularity, blow-up, or resolution of the 3D Navier–Stokes problem is claimed.


## NS3D-T05 — independent audit-path implementation (2026-12-15)

- Added `src/ns3d/t05_audit.py`, which does not import the production solver. It accepts float64 or memmap-backed velocity snapshots and separately computes spectral derivatives, divergence norms, zero-mean pressure from the dealiased Poisson equation, pressure-Poisson residuals, and a second-order centered/one-sided time-differenced momentum residual.
- Added three tests: manufactured periodic pressure recovery; independent trajectory audit of an exact decaying-shear solution; and rejection of nonuniform snapshot times. Focused T05 test suite: 11 passed locally. GitHub Actions PR run [#303](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49516557011) passed: 45 repository tests, including the T05 audit tests, plus the existing T01/T02 reconstruction and artifact steps.
- **Scope:** the independent audit path is implemented and checked on manufactured data. It has not yet audited any NS3D-T05 solver trajectory; no T05 trajectory archive has been generated.
- **Still outstanding:** archive writer/runner, environment and source/config/output hashes, solver-vs-audit pressure comparison, T05 momentum residual evaluation, CKN ball integration, uncertainty analysis, N=48, then N=64.
- **Evidence status:** NEW_ANALYTICAL_RECONSTRUCTION / tested audit implementation only; no numerical experiment status upgrade.


## NS3D-T05 — end-to-end solver/audit smoke run (2026-12-15)

- **Classification:** integration smoke test only; not N=48 reproduction, not historical-data recovery, and not evidence about continuum regularity.
- **Execution:** GitHub Actions run [#312](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49516842268) succeeded. The full repository suite passed (45 tests); the existing T01/T02 reconstruction steps and T05 smoke execution/artifact upload also passed.
- **Configuration:** N=12; \(\nu=0.1\); \(dt=0.001\); \(T=0.004\); 5 float64 velocity snapshots for each of \(\theta=0\) and \(\theta=\pi/2\). Runtime: Python 3.11.18, NumPy 2.4.6, Linux x86_64.
- **Independent audit maxima across both phases and all saved times:** divergence \(L^\infty\) = 7.123738515854745e-15; dealiased pressure-Poisson residual \(L^\infty\) = 8.326672684688674e-17; relative solver-vs-independent pressure \(L^2\) gap = 2.782987313232644e-14; relative momentum residual = 1.5958762869954255e-6. The momentum residual uses second-order finite differences on the saved time grid; it is not a time-continuous residual bound.
- **Archived artifact:** Actions artifact [NS3D-T05-smoke, ID 16866868543](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49516842268); archive SHA-256: `f43ee51ac3fadd3a70f7d6ca916ff94c683347c4540b9b1316622ac0346beca5`; report SHA-256: `1c6e346c7b0e76dad0e06d02873052455ad6212cf7f5598102052ea2ae0dbaa6`. Both phase arrays are float64 and their SHA-256 values are recorded in the report.
- **Interpretation:** this verifies the N=12 production-to-audit data path, precision retention, pressure comparison, and artifact hashing. It does not validate N=48/N=64 dynamics, CKN integration, center search, or uncertainty.
- **Next gate:** review the smoke artifact and implement the memory-bounded N=48 run/archive path. Only after N=48 reproduction and audits pass should N=64 be attempted.


## NS3D-T05 — new repository-native N=48 reconstruction (2026-12-15)

- **Classification:** NEW_RECONSTRUCTION_RUN; not recovery of historical solver or historical CKN values.
- **Execution:** GitHub Actions runs [49517255682](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49517255682) and [49517567160](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49517567160) both succeeded and archived full phase-pair arrays.
- **Configuration:** N=48; nu=0.1; dt=0.0005; T=0.25; save_every=4; 126 snapshots; complex128 Fourier state; float64 physical arrays; classical RK4; two-thirds componentwise truncation; Leray projection.
- **Array hashes (identical across both independent executions):** theta=0: `98fd99ab12f67f3424ed64fe3746bc6ae83da4e6391dd045b9026bda0ad07602`; theta=pi/2: `27ab29362b0088df41a95ed4df0aacd125b3374e527375d8cb102bbf441c4ded`.
- **Independent audit maxima, theta=0:** divergence L-infinity 5.25595e-14; pressure-Poisson L-infinity 8.88178e-15; relative production/independent pressure L2 gap 8.13533e-15; relative finite-difference momentum L2 residual 6.38006e-6.
- **Independent audit maxima, theta=pi/2:** divergence L-infinity 5.53203e-14; pressure-Poisson L-infinity 8.88178e-15; relative pressure gap 8.81882e-15; relative finite-difference momentum L2 residual 6.34883e-6.
- **Caveat:** momentum uses second-order differences on saved snapshots separated by 0.002. These are discrete audit diagnostics, not continuous-time residual bounds or convergence estimates. The two execution reports differ in platform identifier, but both source/configuration hashes and both velocity-array hashes agree.
- **Artifacts:** run 49517255682 artifact 16867462790 (archive digest `sha256:0e766ed44bb51125f6c988d66d67d9471e509176328253b9f25b4e33bc61a9eb`); run 49517567160 artifact 16867846104 (archive digest `sha256:df93b8f7d604cff07473720564978a4ea5fbca894c871e47a9b86b7933104ba9`).
- **CKN implementation:** `src/ns3d/ckn.py` now implements C on all N^3 grid centers and D on a 16^3 center lattice, with fresh independent pressure reconstruction, per-center/per-time local pressure means, periodic voxel-center ball quadrature, and trapezoidal time integration. Constant-field normalization and window checks are unit-tested. The new N=48 CKN execution is pending; historical CKN numbers remain HISTORICAL_REPORTED.
- **Claim boundary:** no continuous-center supremum, rigorous CKN enclosure, different regularity class, singularity, blow-up, or Navier–Stokes regularity theorem is claimed.


### NS3D-T05 — N=48 CKN comparison under center-in-ball voxel quadrature

- **Execution:** GitHub Actions run [49524889347](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49524889347), artifact 16870837334; report SHA-256 `1d85113d26aeafa9bbcb1e183da8d88533945467e8d9ce2f5e96893dff474765`.
- **N=48 C maxima:** theta=0: 34.5519178377; theta=pi/2: 30.9676475547.
- **N=48 C means:** theta=0: 12.6977300203; theta=pi/2: 12.7047119240.
- **N=48 D maxima on 16^3 center lattice:** theta=0: 0.2779696178; theta=pi/2: 0.2226413755.
- **N=48 D means:** theta=0: 0.0818337399; theta=pi/2: 0.0823326384.
- These agree with the historical reported N=48 full-grid C and 16^3 D diagnostics to the displayed precision. The run uses the newly committed solver and same explicit initial-data family, not recovered historical source. Both velocity-array hashes match the independent N=48 audit runs.
- **Quadrature limitation:** the center-in-ball rule selects 251 voxel centers and gives volume 0.5629756544 versus analytic 0.5235987756 (+7.5204%). These values reproduce the reported discrete convention; they are not accurate continuum ball integrals.
- **Sensitivity check:** a 12^3 subcell cut-cell weighted quadrature run is pending. Its results must be reported separately from the center-in-ball convention.
- **Evidence label:** NEW_RECONSTRUCTION_RUN with strong numerical agreement to HISTORICAL_REPORTED CKN values; not historical source recovery, rigorous CKN enclosure, or a continuum supremum.


- **Phase-fibre invariant check from the N=48 arrays:** both phases start at E=7.75 and Omega=8.125; M(0)=1.5 for theta=0 and approximately 0 for theta=pi/2. At T=0.25, the recorded cubic moments are 1.2667215884 and approximately 0, respectively. Final energies are 7.3379408393 and 7.3379408468; final enstrophies are 8.6619630294 and 8.6619617849. These are discrete solver observables, not invariant-in-time quantities; the small differences in E/Omega reflect phase-dependent evolution and numerical discretization.


### NS3D-T05 — N=48 subcell cut-cell quadrature sensitivity

- **Execution:** GitHub Actions run [49525461023](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49525461023), artifact 16871482468; report SHA-256 `6baf2f06a12d854cd1be94470128b0267441fda9abc364715306e0b52ac28f6b`; archive digest `sha256:0bbb606b15d90b149dc6ee9dc63cee28acc6c0894f834db43ac3e99e3160937b`.
- **Quadrature:** 12^3 subcell midpoint estimate of voxel cut-cell fractions; 365 intersecting cells. Discrete ball volume 0.5235270689 vs analytic 0.5235987756 (relative difference -1.3695e-4).
- **C maxima:** 32.18916325 (theta=0), 28.84565791 (theta=pi/2); means 11.80798020, 11.81447287.
- **D maxima on 16^3 lattice:** 0.25321674 (theta=0), 0.20290307 (theta=pi/2); means 0.07486505, 0.07530387.
- **Phase contrast in sampled maxima:** 10.3871% for C and 19.8698% for D, relative to theta=0. Mean contrasts are much smaller: 0.0550% for C and 0.5861% for D.
- The underlying phase arrays are byte-identical to the center-in-ball run; the changed CKN values are due solely to spatial quadrature. This shows the sampled-maxima phase contrast persists under a ball-volume-corrected cut-cell rule, while absolute CKN magnitudes remain quadrature-sensitive.
- **Still outstanding:** temporal quadrature coarsening, local D-center refinement, and N=64 comparison. No continuous-center supremum is claimed.


### NS3D-T05 — uncertainty gates and N64 runner preparation

- Added temporal quadrature coarsening: integrate the same saved instantaneous C/D fields on all 126 snapshots and on a coarser every-other-snapshot set (with the final endpoint retained).
- Added a local D-center grid scan over a 7^3 set of grid centers around the 16^3-lattice maximum. This is a finite grid refinement, not sub-grid interpolation or a continuous supremum.
- Added an N64 run mode with a 16^3 subcell ball-weight preflight; the analytic ball-volume discrepancy is below 2e-4 for the chosen N64 rule.
- Added a gated GitHub Actions N64 job. It only runs on an explicit `[run-n64]` commit on the research branch. N64 has not been launched; it remains gated on the updated N48 temporal and center-refinement audit.
- Latest push CI run [49527822013](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49527822013): 52 tests passed. The updated N48 CKN uncertainty run [49527026090](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49527026090) is still running.


### NS3D-T05 — N=48 temporal coarsening and local D-center grid refinement

- **Execution:** GitHub Actions run [49527026090](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49527026090), artifact 16872028032; report SHA-256 `3b511ff8d5d6f28e6157590f7713d023e7dabafb6819ba90c57fbf83219b3dfa`; archive digest `sha256:18ced05c42152394e561106742cabb3419689c95012e1ee6c4b1334a26bcaa11`.
- **Temporal quadrature:** 126 points at dt=0.002 compared with 64 every-other-snapshot points (nominal dt=0.004, final endpoint retained). Relative Cmax changes: -1.1722e-5 (theta=0), -1.0879e-5 (theta=pi/2). Relative Dmax changes: +3.1282e-5, +3.3263e-5. This measures time-quadrature sensitivity on saved integrands, not PDE time-discretization error.
- **Local D grid refinement:** 343 grid centers within +/-3 nodes of the 16^3-lattice maximum. Refined Dmax: 0.2568683236 at [0,13,12] (theta=0), 0.2073491199 at [44,13,12] (theta=pi/2), respectively +1.4421% and +2.1912% over the coarse lattice maxima.
- **Refined sampled D phase gap:** 19.2780% relative to theta=0. This remains a finite grid-center scan, not sub-grid interpolation or a continuous-center supremum.
- **C scan:** already covers all N^3 grid centers; maxima remain 32.18916325 and 28.84565791 under the cut-cell quadrature.
- **Conclusion:** temporal quadrature coarsening is small for these saved integrands; center sampling changes D maxima by about 1.4–2.2%. The phase-conditioned sampled-maxima contrast persists. N64 remains gated; PDE time-step convergence and continuous-center enclosure are still outstanding.


### NS3D-T05 — N=48 half-step and CKN audit review (2026-12-15)

- **N=48 RK4 step-halving:** baseline run #49517567160 (dt=0.0005, save_every=4) compared with run #49528633328 (dt=0.00025, save_every=8). Both archive the same 126 physical snapshot times over [0,0.25], spaced by 0.002. Production solver and independent-audit source hashes agree across the two reports; the runner/configuration hashes differ as expected. Both phase arrays were verified finite, float64, hash-consistent, and the two ZIP archives passed CRC/integrity checks.
- **Matched-time trajectory differences:** theta=0 global relative L2 difference 1.6585e-14; theta=pi/2 1.6113e-14. Final-snapshot relative L2 differences are 2.8538e-14 and 2.7743e-14. This is a strong step-halving consistency check for this finite-resolution run, not a proof of a temporal convergence rate or spatial convergence.
- **Half-step artifact:** ID 16872548426; archive SHA-256 af34d225d072194bb87e7a26f7684a64c496227e4f1918a6fa456e5ff4c582f4; report SHA-256 5bb7060463a1a4ac29acca15652b9617a49332278ee6eaeda5d13019f4701339.
- **N=48 CKN cut-cell report re-inspected:** run #49527026090, artifact 16872028032; archive SHA-256 18ced05c42152394e561106742cabb3419689c95012e1ee6c4b1334a26bcaa11; report SHA-256 3b511ff8d5d6f28e6157590f7713d023e7dabafb6819ba90c57fbf83219b3dfa. ZIP integrity, report checksum, and both velocity-array checksums pass.
- **CKN cut-cell geometry:** 365 intersecting voxels, 12^3 subcell-midpoint fraction estimate; discrete ball volume 0.5235270689 versus analytic 0.5235987756 (relative error -1.3695e-4). By contrast, the center-in-ball historical voxel rule has +7.5204% ball-volume bias. This explains a material quadrature dependence in the absolute CKN maxima.
- **Cut-cell CKN values (theta=0 / pi/2):** C sampled maxima 32.18916325 / 28.84565791; C means over all 48^3 centers 11.80798020 / 11.81447287; D maxima on 16^3 centers 0.25321674 / 0.20290307; D means 0.07486505 / 0.07530387. The local 7^3 grid-center refinement gives D maxima 0.25686832 / 0.20734912.
- **Sampled phase contrasts:** theta=0 relative excess over pi/2 is 10.3871% for Cmax, 19.8698% for coarse-lattice Dmax, and 19.2780% for refined sampled Dmax. The corresponding means differ by only -0.0550% (C) and -0.5861% (D), with the sign indicating the pi/2 mean is slightly larger. These are phase-conditioned finite-grid diagnostic contrasts, not regularity classifications.
- **Temporal quadrature check:** 126 saved times compared with 64 every-other-snapshot times. Relative Cmax changes are -1.1722e-5 / -1.0879e-5; Dmax changes +3.1282e-5 / +3.3263e-5. This measures temporal integration sensitivity on the saved fields, not PDE time-step error.
- **Center-search limitation:** C is scanned over all 48^3 grid centers. D uses a 16^3 periodic lattice and then 343 neighboring grid centers around its coarse maximum. Neither is a continuous-center supremum; no rigorous CKN enclosure has been constructed.
- **Evidence label:** N=48 is a hash-verified NEW_RECONSTRUCTION_RUN with independent discrete audits and a matched-time RK4 step-halving check. It is not historical source recovery or historical reproduction.
- **N=64 gate:** the above N=48 trajectory, audit, CKN quadrature, temporal coarsening, and local-center refinement checks have been completed. The N=64 job is now explicitly triggered for the same phase pair, nu=0.1, T=0.25, dt=0.0005, save_every=4, with 16^3 subcell quadrature preflight. N=64 output remains pending and must be independently inspected before any resolution-comparison claim.
- **Claim boundary:** no continuous-center supremum, rigorous CKN criterion enclosure, singularity, blow-up, different regularity class, or Navier–Stokes regularity theorem is claimed.


### NS3D-T05 — correction to historical D-value comparison

The center-in-ball N=48 report reproduces the historical-style C maxima to the displayed precision, but its D maxima are **not** a numerical match to the historical values recorded above. The current center-in-ball D maxima are 0.27796962 (theta=0) and 0.22264138 (theta=pi/2), compared with historical reported values 0.2819781 and 0.2275061. The differences are approximately -1.42% and -2.14%, respectively. The later cut-cell D values use a different spatial quadrature and must not be presented as a direct reproduction of those historical D values. The historical pressure reconstruction, local-mean convention, and center refinement procedure are not fully recovered. Treat the C comparison as agreement of the reported discrete C statistic only; treat D as **PARTIALLY_REPRODUCED / convention-sensitive**, pending recovery of the exact historical calculation.
