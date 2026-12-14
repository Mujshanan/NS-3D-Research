# NS3D-T01 — eight-way ordered triad partition

## Status and provenance

This is a **new deterministic reconstruction protocol** based on the historical
T01 summary. It is not recovery of the original Deepnote notebook, coefficient
serialization, scripts, or raw output. The historical record reports grids
8, 10, 12; seeds 17, 29; cutoffs 1.5, 2.5, 3.5; 4/4 unit tests; 12/12
physical-space comparisons; and maximum discrepancy
2.740863092043355e-16. Those historical counts and values are not attributed
to this implementation.

## Definition

For a real divergence-free Fourier field
`u(x)=Σ_k U_k exp(i k·x)` on the 2π-periodic cube, define
`ω_k = i k × U_k` and
`S_k = i(k⊗U_k + U_k⊗k)/2`. The instantaneous stretching integral per
unit volume is evaluated by the ordered convolution
`P = Σ_{k+p+q=0} ω_k · S_p ω_q`.

Each ordered triple is assigned one of eight labels in slot order
(vorticity k, strain p, vorticity q). A slot is L when `|k| < κ`, and H
otherwise. Thus the eight bins are LLL, LLH, LHL, LHH, HLL, HLH, HHL,
and HHH. The cutoff convention is explicit for this reconstruction; the
historical convention has not been recovered.

## Deterministic field family

For seeds 17 and 29, coefficients are generated on all nonzero integer
wavevectors in [-2,2]^3. One representative from each ±k pair is sampled
from a seeded complex Gaussian vector and orthogonally projected onto k-perp,
then normalized. Negative modes are Hermitian conjugates. This produces a
real, divergence-free trigonometric polynomial with componentwise support
K=2.

## Independent physical-space check and aliasing

The physical evaluator samples u and ∇u, forms curl(u) and the symmetric
gradient, then computes the grid average of ω·Sω. It does not call the
spectral triad routine. For a cubic product with componentwise support K,
the product frequencies satisfy |m_j|≤3K. The condition 3K<N excludes
nonzero multiples of N and the Nyquist boundary from contaminating the
sampled zero mode. Here K=2, so N=8,10,12 are alias-safe; N=6 is rejected.

The runner evaluates 2 seeds × 3 cutoffs × 3 grid sizes = 18 cases.
The spectral partition is computed at each cutoff, while the independent
physical-space total is compared against the spectral total. All raw
configuration, outputs, environment versions, and source hashes are written
to JSON with a SHA-256 sidecar.

## Claim boundary

A successful run verifies completeness of the eight-way partition and
spectral/physical agreement for this explicitly specified finite Fourier
family and finite grid matrix. It does not reproduce the historical numerical
matrix, prove a continuum aliasing theorem for arbitrary fields, or establish
a Navier–Stokes regularity, blow-up, or predictive-sufficiency theorem.
