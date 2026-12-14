# RIPS-E21-E — preregistered sensor-grid phase-shift audit

**Status:** frozen before E21-E numerical execution. This is a follow-up diagnostic; E21-C and E21-D are not modified.

## 1. Question

E21-C compared nested sensor grids at one fixed origin. E21-D found substantial unresolved spatial-frequency content. E21-E tests whether the sampled separation endpoint depends on the phase (translation) of a regular sensor grid when its density is held fixed.

## 2. Frozen trajectories and model

- Reconstruct the exact 24 E21-C pairs using its frozen deterministic generator.
- Reuse the same forced periodic 2D vorticity Fourier–Galerkin model, N=48, strict rectangular two-thirds dealiasing, RK4, T=0.8, viscosities, seeds and perturbation levels.
- Integrate each pair once using E21-C baseline dt=0.005 and sample interval 0.01 (81 saved times).
- Do not generate new pairs, change the sensor tolerance, or alter E21-C/D.
- Source E21-C commit: `891daa6367100bcfd648a578908bd5c01249fbcf`.
- Source E21-D commit: `818e3a07784b1beb253e17eaeca0a9a535470079`.

## 3. Sensor layouts and complete phase enumeration

For a square grid with side m in {4,8,16}, define step s=48/m. For every integer offset pair (dx,dy) in {0,...,s-1}², use sensor coordinates x_i=(dx+i*s) mod 48, y_j=(dy+j*s) mod 48, for i,j=0,...,m-1.

This enumerates every distinct integer-grid translation of the regular periodic lattice at that density:
- 4×4: 144 phase offsets;
- 8×8: 36 phase offsets;
- 16×16: 9 phase offsets.

The (0,0) phase is exactly the E21-C grid. All offsets are equally enumerated; no offset is selected after observing outcomes.

## 4. Endpoint and outcomes

For each pair, phase and time, compute normalized sensor RMS difference using the exact E21-C fixed base-state RMS denominator. The phase endpoint is the maximum over the same 81 saved times:
`D_sensor(m,dx,dy)=max_t RMS(S_{m,dx,dy}(omega_1(t)-omega_2(t)))/RMS(omega_base(0))`.

Also report maximum normalized pointwise sensor difference and the time of each endpoint. A sampled violation is D_sensor > 0.01, solely for continuity with E21-C. This threshold is not recalibrated.

## 5. Primary reconstruction gate

At (dx,dy)=(0,0), reproduce the E21-C min/max/median endpoint envelope within absolute tolerance 5e-4 for each sensor count, with exactly 24 pairs and 24/24 sampled violations. If this gate fails, the phase-shift interpretation is aborted and the run fails.

## 6. Analysis

Report all 4,536 pair-phase endpoints (24 pairs × 189 layouts), the endpoint distribution across phases, per-pair phase minimum/median/maximum and max/min ratio, phase-wise violation counts and proportions, and the (0,0) origin reconstruction separately.

Treat the 24 physical pairs as the experimental units. Phase translations are repeated observations of the same pair, not independent physical samples. Summaries over pair-phase rows are descriptive and must not be presented as 4,536 independent trials. Do not fit a predictive model or claim causal isolation of aliasing.

## 7. Interpretation boundaries

This is a finite-dimensional, finite-horizon, complete integer-phase enumeration for the declared regular periodic grids and 24-pair family. It does not establish an all-pairs fibre bound, a continuum sampling theorem, a universal sensor-density law, or a 3D Navier–Stokes conclusion. Phase sensitivity is not itself proof of aliasing as the unique mechanism.

## 8. Reproducibility

Emit JSON, a 4,536-row pair-phase CSV, SHA-256 sidecar and CI run ID. Acceptance tests verify phase cardinalities, exact periodic grid construction, endpoint cardinalities and the E21-C origin reconstruction gate.
