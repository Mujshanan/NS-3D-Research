# RIPS-E21-E — preregistered sensor-grid phase-shift experiment

**Status:** frozen protocol before execution. Follow-up to E21-C and E21-D. No changes to either prior experiment.

## 1. Question

For the same E21-C state pairs and trajectories, how much do finite-horizon sensor-gap measurements vary when a regular Cartesian sensor grid is translated periodically while its density and geometry remain unchanged?

This isolates placement/phase sensitivity from sensor-count changes. It is not a new predictive-sufficiency fibre test for translated grids because the E21-C perturbations were constructed to be indistinguishable on the original, unshifted 16x16 grid, not on every translated grid.

## 2. Frozen source and dynamics

- Reconstruct exactly the 24 E21-C pairs with the original deterministic generator.
- Integrate each pair exactly once using the E21-C baseline model and settings: forced periodic 2D vorticity Fourier-Galerkin, N=48, strict rectangular two-thirds dealiasing, RK4, T=0.8, dt=0.005, sample interval 0.01, 81 saved samples.
- Same viscosities, seeds, perturbation levels, base-state normalization and Fourier initial conditions as E21-C.
- No new initial states, no new solver, no timestep changes, and no changes to E21-C or E21-D.
- E21-C source commit: `891daa6367100bcfd648a578908bd5c01249fbcf`.
- E21-D source commit: `818e3a07784b1beb253e17eaeca0a9a535470079`.

## 3. Sensor grids and phase sweep

For a grid with m sensors per coordinate, m in {4,8,16}, let s=N/m. The unshifted coordinate indices are {0,s,2s,...,(m-1)s}. Enumerate every distinct integer periodic translation:
`(ox,oy) in {0,...,s-1} x {0,...,s-1}`.
The translated coordinate indices are
`(ox + k*s) mod N` and `(oy + l*s) mod N`, for k,l=0,...,m-1.

This gives a complete phase sweep over distinct placements modulo the grid spacing:
- 4x4 (16 sensors): 12x12 = 144 phases.
- 8x8 (64 sensors): 6x6 = 36 phases.
- 16x16 (256 sensors): 3x3 = 9 phases.
- Total: 189 phase layouts per pair, 4,536 pair-phase outcomes across 24 pairs.

All grids retain the same sensor count, regular spacing, periodic boundary convention and Cartesian geometry. The zero offset is exactly the original E21-C layout.

## 4. Endpoints

For each pair, grid resolution and phase offset, evaluate the same normalized sampled RMS separation at all 81 saved times:
`D_phase(t)=RMS(delta sampled on translated grid)/base_RMS`.

Record:
1. Initial translated-grid mismatch `D_phase(0)`.
2. Maximum sampled separation `max_t D_phase(t)` and its time.
3. Maximum positive growth relative to that phase's own initial mismatch:
   `max_t max(D_phase(t)-D_phase(0),0)`.
4. Time series sample count and phase coordinates.

For each pair and sensor count, summarize the complete phase distribution: minimum, median, maximum, range, phase offsets attaining minimum/maximum, median initial mismatch, and median maximum positive growth. Also report the unshifted (0,0) result for direct E21-C comparison.

The original epsilon_sensor=0.01 may be shown as a reference line only. Do not label translated-grid outcomes as predictive-sufficiency violations or passes: translated grids generally do not have zero initial mismatch for these pairs.

## 5. Analysis

Primary descriptive contrasts:
- Within-pair phase range at fixed sensor count.
- Between-resolution comparison of those phase ranges.
- Initial mismatch versus maximum separation and maximum positive growth.
- Difference between the unshifted phase and the phase-median result.

No regression, causal attribution, selected-best-phase claim, or pooling of E21-A/B/C. Do not infer monotonicity across resolutions or universal sensor-placement behavior.

## 6. Interpretation boundaries

This is a deterministic finite-dimensional, finite-horizon observation-placement robustness study on the E21-C pair family. It measures sensitivity of the observation operator's reported gap to grid phase. It is not a translated-grid fibre test, all-pairs certificate, continuum result, universal sampling theorem, 3D Navier-Stokes result, or blow-up/regularity result.

## 7. Reproducibility and acceptance

- Exactly 24 pairs, 81 saved samples per trajectory, 189 phase layouts per pair and 4,536 pair-phase rows.
- Every phase has the exact declared sensor count and unique coordinates.
- Zero phase exactly matches E21-C sensor coordinates and endpoint within 5e-4.
- Zero-phase initial mismatch is <=1e-10; translated phases are not required to be initially indistinguishable.
- Emit JSON, 4,536-row CSV, SHA-256 sidecar, and CI run ID.
