# RIPS-E21-D — preregistered spatial-structure and sampling-aliasing audit

**Status:** protocol frozen before the E21-D execution. This is a diagnostic follow-up to E21-C, not a replacement or amendment.

## 1. Question

E21-C found that all 24 sampled pairs exceeded the fixed sensor-separation tolerance at each of 16, 64 and 256 sensors. The median endpoint changed across nested resolutions, while individual pairs moved in both directions.

E21-D asks whether those resolution-dependent sampled values are accompanied by (a) changes in the full-grid separation field, (b) unresolved spatial-frequency content, and (c) aliasing of that unresolved content into the sampled sensor grids.

## 2. Frozen source data and model

- Reconstruct the exact 24 E21-C pairs from its frozen generator and deterministic seeds.
- Reuse the same pair construction, N=48 forced periodic 2D vorticity Fourier–Galerkin model, strict rectangular two-thirds dealiasing, RK4 solver, T=0.8, viscosity/seed/perturbation combinations and baseline dt=0.005/sample interval=0.01.
- Do not generate new pairs, change the sensor grids, or modify E21-C.
- Source E21-C commit: `891daa6367100bcfd648a578908bd5c01249fbcf`.
- Source artifact SHA-256: `74ac154f92ce6aa5a8acd16e12f9e9da6dfe17380d0d32df8d9300dad81e6129`.
- Source JSON SHA-256: `4a3e460bce801afacb598106a32ab75afd3374abcbd28d4d80836768c1483569`.
- Source baseline CSV SHA-256: `531fde9aa63658a8166cb44accf3b2d73ab4a8afd073492b34a3fb441d9e619f`.

## 3. Primary reconstruction check

Recompute the E21-C primary endpoint for every pair and each grid. Require exactly 24 pairs and 72 pair-resolution outcomes. The recomputed violation count must be 24/24 at each resolution. The recomputed per-resolution minimum, maximum and median must agree with the frozen E21-C summary within absolute tolerance 5e-4. Failure aborts the spatial interpretation and is reported as a reconstruction mismatch.

## 4. Spatial and aliasing diagnostics

For each pair and each saved trajectory sample, form the physical difference field
`delta(x,y,t)=omega_1-omega_2` on the full 48×48 grid.

For each m×m sensor grid, m in {4,8,16}, compute:

1. Full-grid RMS of delta, normalized by the fixed E21-C base-state RMS.
2. Sensor-grid RMS of delta, using the exact E21-C sensor indices and same denominator.
3. Sensor/full-grid RMS ratio (descriptive; not assumed monotone).
4. A rectangular resolved-band projection retaining Fourier modes with |kx|<m/2 and |ky|<m/2. Report the sampled RMS of this low-pass field.
5. The sampled RMS of the complementary high-pass field. This is the unresolved contribution actually present at the sensor locations, and therefore a direct diagnostic of aliasing contamination for this sampling grid.
6. The fraction of full-grid difference-field spectral energy outside the resolved rectangle.

For each pair and resolution, report maxima over the same 81 saved times for items 1–3 and 5–6, and the corresponding time of the maximum. Report the low/high sampled contributions at the time of maximum sensor RMS as well. Use NumPy FFT conventions and Parseval-consistent normalization.

The resolved rectangle is a diagnostic convention tied to the regular sensor grid, not a claim that the nonlinear solution is band-limited. High-pass sampled values can cancel or reinforce low-pass sampled values; do not treat their RMS as an additive decomposition of the total sensor RMS.

## 5. Analysis

Publish pair-level values and per-resolution descriptive summaries (median, range) for:
- full-grid separation;
- sensor/full-grid ratio;
- high-pass sampled contribution;
- unresolved spectral-energy fraction.

Do not fit a predictive model, infer causality, select a preferred grid, or pool E21-A/B/C. No post-hoc threshold is introduced. E21-C remains the sole source of the sampled-violation classification.

## 6. Interpretation boundaries

This is a deterministic reconstruction and finite-grid diagnostic for the declared 24-pair family and finite horizon. It cannot establish an all-pairs fibre bound, a continuum resolution law, a universal sampling theorem, a 3D Navier–Stokes conclusion, or a blow-up/regularity result. A high unresolved fraction is not itself proof that aliasing caused a particular pair's sensor separation. A low fraction is not an all-pairs certificate.

## 7. Outputs and reproducibility

The run must emit JSON, a 72-row pair-resolution CSV, SHA-256 sidecar, and CI run identifier. Acceptance tests must verify nested grid cardinalities, spectral decomposition consistency, exact pair/outcome cardinalities, and the E21-C reconstruction envelope before interpretation.
