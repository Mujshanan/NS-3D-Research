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
