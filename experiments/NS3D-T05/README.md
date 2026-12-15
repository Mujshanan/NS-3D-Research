# NS3D-T05 — phase-fibre CKN diagnostic study

## Research question

For two divergence-free 3D periodic Navier–Stokes initial states with matched Fourier-mode magnitudes, energy, and enstrophy, do finite-scale Caffarelli–Kohn–Nirenberg (CKN) cylinder diagnostics remain phase-dependent after quotienting out translations?

This is a finite-resolution numerical diagnostic study. It is not a proof of different regularity classes, singularity, blow-up, or a solution to the 3D Navier–Stokes existence and smoothness problem.

## Initial-data family

On the periodic torus Τ^3 = [0,2π]^3, use

u_0^(a,g,b) = C cos(z)e_1
  + [A cos(x+a) + D cos(2x+g)]e_2
  + B cos(y+b)e_3.

The field is divergence-free. Its phase-independent mean energy and enstrophy are

E = (A^2 + B^2 + C^2 + D^2)/2,
Omega = (A^2 + B^2 + C^2 + 4D^2)/2.

The translation-quotient phase is theta = g - 2a. The translation-invariant cubic observable is

M = <u_2^3> = (3 A^2 D / 4) cos(theta).

The initial derivative identity recorded for this family is M'(0) = -6 nu M(0), subject to the stated unforced periodic NS evolution.

## Numerical configuration

- Amplitudes: A=2, D=0.5, B=3, C=1.5.
- Viscosity: nu=0.1.
- Initial phases: theta=0 and theta=pi/2, represented by (a,g,b)=(0,0,0) and (0,pi/2,0).
- Initial energy: E=7.75 for both.
- Initial enstrophy: Omega=8.125 for both.
- Domain: [0,2pi]^3, periodic.
- Solver reported: Fourier pseudospectral, two-thirds dealiasing, Leray projection, classical RK4.
- Final time: t0=0.25.
- CKN radius: r=0.5; time interval [0,0.25].
- CKN pressure diagnostic subtracts the local ball mean separately for every ball and time.
- Spatial time integration: trapezoidal rule.
- CKN definitions:
  C(r,x0,t0)=r^-2 integral_(t0-r^2)^t0 integral_(B_r(x0)) |u|^3 dx dt,
  D(r,x0,t0)=r^-2 integral_(t0-r^2)^t0 integral_(B_r(x0)) |p-(p)_(B_r(x0))(t)|^(3/2) dx dt.

## Results reported from the research session

### Resolution sweep, 64-center lattice

| N | Phase | max C | mean C | max D | mean D |
|---:|---:|---:|---:|---:|---:|
| 24 | 0 | 27.3877 | 11.5312 | 0.22117 | 0.06090 |
| 24 | pi/2 | 24.6765 | 11.2269 | 0.17523 | 0.05787 |
| 32 | 0 | 34.2989 | 14.5448 | 0.30921 | 0.08496 |
| 32 | pi/2 | 30.9105 | 14.1830 | 0.24690 | 0.08150 |
| 40 | 0 | 31.9370 | 13.5281 | 0.28029 | 0.07669 |
| 40 | pi/2 | 28.7751 | 13.1856 | 0.22473 | 0.07380 |
| 48 | 0 | 31.5771 | 13.3669 | 0.27797 | 0.07626 |
| 48 | pi/2 | 28.4550 | 13.0288 | 0.22106 | 0.07308 |

### N=48 center refinement

- Full-grid C center scan: maxima 34.5519177 (theta=0) and 30.9676476 (theta=pi/2); means 12.6977300 and 12.7047119.
- D on a 16^3 = 4096-center lattice: maxima 0.2779696 and 0.2226414; means 0.0818337 and 0.0823326.
- Local sub-grid refinement around candidate maxima: C maxima unchanged at 34.5519178 and 30.9676476; D maxima 0.2819781 and 0.2275061.
- The local D search on dt=0.0005 pressure snapshots agreed with the original-step values to better than 6e-9.

### N=48 temporal refinement

Both phases were rerun with dt=0.0005 versus dt=0.001, T=0.25, 500 steps, and 126 saved snapshots. M, energy, and enstrophy histories at common times differed by less than approximately 6e-13 between the two time steps. Maximum divergence was approximately 1.6–1.7e-17 in the half-step run.

The half-step snapshots stored u and p as float32. The evolved Fourier state was double precision. Consequently, the saved pressure snapshots are not adequate for a stringent independent double-precision pressure residual audit.

## Evidence classification and reproducibility caveat

**Status: PARTIALLY_REPRODUCED / research-session numerical evidence; repository reproduction pending.**

The numerical values above are carried forward from the research session and its Notion record. At this update, the simulation source, complete raw arrays, environment lock, and machine-readable output bundle have not been committed to this repository. Do not treat this markdown transcription as a reproducible execution artifact or as CI-verified output. A repository-native runner, tests, raw outputs, hashes, and independent checks are still required before upgrading the status to REPRODUCED.

## Claim boundary

The evidence supports the limited observation that, for this specified numerical example, matched initial Fourier magnitudes, energy, and enstrophy do not determine the reported finite-scale CKN diagnostics: phase-conditioned differences persist across the reported N=24,32,40,48 sweep, N=48 time-step halving, denser center scans, and local sub-grid refinement.

It does not establish:
- a continuous global supremum over all cylinder centers;
- rigorous CKN integral bounds;
- a completed independent double-precision pressure or momentum residual audit;
- different regularity classifications for the two states;
- singularity or blow-up;
- any resolution of the 3D Navier–Stokes existence and smoothness problem.

The initial two-tail-mode family previously considered is a translation orbit and is not the principal dynamical phase-fibre result. The corrected theta=0 versus theta=pi/2 pair is the relevant comparison; the earlier theta=0 versus theta=pi pair was discarded as symmetry-related.

## Next validation steps

1. Recover or recreate a repository-native double-precision solver and archive exact source/configuration hashes.
2. Reproduce N=48 before using it as a baseline.
3. Reconstruct pressure independently from each double-precision velocity state using the periodic pressure-Poisson equation; report absolute and relative residuals.
4. Evaluate divergence and momentum residuals independently.
5. Run N=64 sequentially for the two phases, with memory-safe output streaming.
6. Repeat CKN calculations and center refinement; distinguish sampled maxima from continuous suprema.
7. Quantify spatial, temporal, pressure, quadrature, and center-search uncertainty before interpreting phase gaps.
8. Archive raw output, environment, hashes, and CI evidence.

## Current execution status — 2026-12-15

N=64 has **not** been run. Independent double-precision pressure and momentum audits have **not** been completed. The data-analysis execution request for N=64 was rejected by the current usage limit; no alternate executor was used. The existing N=48 research-session results remain the latest numerical evidence.


## Repository audit update — 2026-12-15

A small data-analysis execution probe succeeded, but this did not make the historical PDE run reproducible. A scoped repository code search found no NS3D-T05 solver implementation, and this repository still lacks the complete source/configuration, environment lock, and raw trajectory bundle required to reproduce N=48. Accordingly, no N=48 rerun, pressure audit, momentum audit, or N=64 simulation was performed in this session. The historical numerical tables above remain research-session evidence only.

A new [repository reproduction and residual-audit protocol](VALIDATION_PROTOCOL.md) now defines explicit source/configuration, precision, pressure, divergence, momentum, sequential N=64, CKN, and uncertainty gates. This is a documentation improvement, not a numerical reproduction or new numerical result.


## New repository-native N=48 reconstruction — 2026-12-15

**Classification: NEW_RECONSTRUCTION_RUN; not recovery of the historical solver or its CKN results.**

Two independent GitHub Actions executions completed successfully:
- [Run #1](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49517255682), artifact ID 16867462790, archive digest `sha256:0e766ed44bb51125f6c988d66d67d9471e509176328253b9f25b4e33bc61a9eb`.
- [Run #2](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49517567160), artifact ID 16867846104, archive digest `sha256:df93b8f7d604cff07473720564978a4ea5fbca894c871e47a9b86b7933104ba9`.

Both used N=48, nu=0.1, dt=0.0005, T=0.25, save_every=4, 126 snapshots, complex128 Fourier state, and float64 physical snapshots. The two phase-array files are byte-for-byte identical across the independent executions:
- theta=0: `98fd99ab12f67f3424ed64fe3746bc6ae83da4e6391dd045b9026bda0ad07602`
- theta=pi/2: `27ab29362b0088df41a95ed4df0aacd125b3374e527375d8cb102bbf441c4ded`

The report files differ only in recorded platform string (the two hosted runners used different Linux kernel/host identifiers); source hashes, configuration, and velocity arrays agree.

### Independent N=48 audit

| Metric | theta=0 | theta=pi/2 |
|---|---:|---:|
| Maximum divergence L-infinity | 5.25595e-14 | 5.53203e-14 |
| Maximum pressure-Poisson residual L-infinity | 8.88178e-15 | 8.88178e-15 |
| Maximum relative production/independent pressure L2 gap | 8.13533e-15 | 8.81882e-15 |
| Maximum relative finite-difference momentum L2 residual | 6.38006e-6 | 6.34883e-6 |

The momentum diagnostic uses a second-order derivative from the saved snapshots (spacing 0.002). It is a finite-difference residual, not a continuous-time residual bound. The pressure and divergence diagnostics establish numerical consistency of the archived fields and independent audit path, not convergence or regularity.

### New CKN implementation gate

The repository now includes `src/ns3d/ckn.py` and tests for periodic ball offsets, constant-field C normalization, zero pressure deviation, and cylinder-window validation. The N=48 runner has been extended to compute:
- C at every N^3 grid center;
- D at a 16^3 periodic center lattice;
- a fresh pressure-Poisson reconstruction at every saved time;
- a separate local pressure mean for each center and time;
- trapezoidal time integration and voxel-center periodic ball quadrature.

The CKN outputs from this new runner are not yet available. The spatial ball quadrature is finite-resolution and voxel-centered; maxima are sampled-center maxima, not continuous-center suprema. The historical CKN tables above remain historical reports until a new CKN run and uncertainty checks are archived.


### N=48 CKN reproduction check — center-in-ball voxel convention

GitHub Actions run [49524889347](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49524889347) completed the N=48 phase pair and archived artifact [16870837334](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49524889347). Report SHA-256: `1d85113d26aeafa9bbcb1e183da8d88533945467e8d9ce2f5e96893dff474765`.

The center-in-ball voxel quadrature returned:
| Diagnostic | theta=0 | theta=pi/2 |
|---|---:|---:|
| Full-grid C maximum | 34.5519178377 | 30.9676475547 |
| Full-grid C mean | 12.6977300203 | 12.7047119240 |
| 16^3-lattice D maximum | 0.2779696178 | 0.2226413755 |
| 16^3-lattice D mean | 0.0818337399 | 0.0823326384 |

These match the prior research-session N=48 center-scan values to the reported precision. The trajectory arrays have the same SHA-256 values as the two independent N=48 audit runs above. This is strong evidence that the specified initial family and discrete diagnostic convention reproduce the reported N=48 phase-conditioned CKN values in the new solver reconstruction. It does not recover historical source or certify a continuum statement.

The center-in-ball rule includes 251 grid points in the radius-0.5 ball and gives a discrete volume of 0.5629756544 versus analytic volume 0.5235987756 (relative difference +7.5204%). A separate 12^3 subcell cut-cell rule is being run as a quadrature sensitivity check; it must be reported separately and not silently substituted into this historical-comparison result.


### N=48 cut-cell quadrature sensitivity run

GitHub Actions run [49525461023](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49525461023) completed with artifact [16871482468](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49525461023). The cut-cell report SHA-256 is `6baf2f06a12d854cd1be94470128b0267441fda9abc364715306e0b52ac28f6b`; artifact archive digest is `sha256:0bbb606b15d90b149dc6ee9dc63cee28acc6c0894f834db43ac3e99e3160937b`.

The 12^3 subcell cut-cell quadrature gives discrete ball volume 0.5235270689 versus analytic 0.5235987756 (relative difference -0.013695%). Its CKN values are:
| Diagnostic | theta=0 | theta=pi/2 |
|---|---:|---:|
| Full-grid C maximum | 32.18916325 | 28.84565791 |
| Full-grid C mean | 11.80798020 | 11.81447287 |
| 16^3-lattice D maximum | 0.25321674 | 0.20290307 |
| 16^3-lattice D mean | 0.07486505 | 0.07530387 |

The underlying velocity-array hashes are unchanged from the center-in-ball run. Thus the difference is quadrature convention, not a different PDE trajectory. Relative to theta=0, the phase gap in the sampled maxima is 10.39% for C and 19.87% for D; the phase gaps in the means are much smaller (about 0.055% and 0.586%). The sampled-maxima phase contrast therefore persists under the cut-cell volume correction, while the absolute diagnostic values are materially quadrature-sensitive.

Both center sets remain finite samples: C uses all N^3 grid centers and D uses a 16^3 lattice. Continuous-center maximization, local sub-grid refinement, and temporal quadrature coarsening checks remain outstanding.


### N=48 temporal coarsening and local D-center grid refinement

The updated cut-cell run [49527026090](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49527026090) completed and archived artifact [16872028032](https://github.com/Mujshanan/NS-3D-Research/actions/runs/49527026090). Report SHA-256: `3b511ff8d5d6f28e6157590f7713d023e7dabafb6819ba90c57fbf83219b3dfa`; artifact digest: `sha256:18ced05c42152394e561106742cabb3419689c95012e1ee6c4b1334a26bcaa11`.

Temporal quadrature was recomputed using 126 saved times (dt=0.002) and a 64-point every-other-snapshot set (nominal dt=0.004, retaining the final endpoint). Relative changes in the sampled maxima were:
- C maximum: -1.1722e-5 (theta=0), -1.0879e-5 (theta=pi/2);
- D maximum on the 16^3 lattice: +3.1282e-5 (theta=0), +3.3263e-5 (theta=pi/2).

This is a time-quadrature sensitivity check on the archived integrands, not a PDE time-step convergence test.

A second D search evaluated all grid centers in a 7^3 neighborhood around each 16^3-lattice maximum:
| Diagnostic | theta=0 | theta=pi/2 |
|---|---:|---:|
| 16^3-lattice D maximum | 0.25321674 | 0.20290307 |
| Local 7^3 grid-center D maximum | 0.25686832 | 0.20734912 |
| Increase over coarse lattice | 1.4421% | 2.1912% |
| Refined grid-center index | [0,13,12] | [44,13,12] |

The refined sampled-maxima phase gap is 19.2780%. This search improves the center sampling but is not sub-grid interpolation or a continuous-center supremum. The C maximum is already scanned over all N^3 grid centers.

The two velocity-array hashes remain unchanged from the earlier N=48 runs. N=64 is now prepared behind a separate explicit CI gate, but remains unlaunched pending review of these N=48 uncertainty diagnostics.
