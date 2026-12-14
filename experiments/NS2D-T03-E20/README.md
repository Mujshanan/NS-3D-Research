# NS2D-T03-E20 — Finite-horizon observable determining cutoff

## Definition and scope

For a declared admissible set A, observable H with declared metric and
normalization, horizon T, tolerance epsilon, and nested spectral projections
Psi_K, the target is

D_{H,T}^A(K) = sup_{u1,u2 in A: Psi_K(u1)=Psi_K(u2)} sup_{0<=t<=T}
d_Y(H(phi_t u1), H(phi_t u2))

and Lambda_{H,T,epsilon}^A = inf{K: D_{H,T}^A(K)<=epsilon}, with
inf(empty)=infinity.

The numerical experiment does not evaluate this all-pairs supremum. It
reports sampled maxima over a predeclared finite family of paired initial
states. Each sampled maximum is a lower bound on the true supremum.

## Ordered limit question

The exact cutoff is non-decreasing in T and as epsilon decreases. Thus the
extended limits exist by monotonicity (possibly as infinity):

1. Lambda_{H,infinity,epsilon}^A = lim_{T->infinity} Lambda_{H,T,epsilon}^A.
2. Lambda_{H,infinity,0}^A = lim_{epsilon downarrow 0}
   Lambda_{H,infinity,epsilon}^A.

No identification with Cheskidov–Dai–Kavlie 2018 is claimed. Their quantity
is solution-dependent, time-dependent, and controlled in time average on the
weak global attractor. This experiment studies a fixed initial cutoff and a
worst-case pairwise finite-horizon observable discrepancy. A theoretical
comparison requires a uniform-initial-data asymptotic determining scale and
assumptions controlling transient separation.

The updated literature comparison is Cheskidov–Peng (arXiv 2024; published
2026), on optimal upper bounds for time-averaged determining wavenumbers
across intermittency dimensions. This is a comparison target, not a theorem
identifying the two definitions.

## Two-phase numerical protocol

- Phase A: empirical cutoff discovery with deterministic seeds 11, 23, 37.
- Phase B: fresh seeds 101, 202, 303 and three unresolved-tail geometries
  (Gaussian, shell-concentrated, sparse) at discovered candidate cutoffs.
- A Phase B violating pair is an adversarial counterexample for that cutoff,
  within the tested finite-dimensional admissible family.
- Passing Phase A and B samples is not an upper-bound certificate.
- The admissible family is the finite-dimensional Galerkin states generated
  by the paired initialization protocol, not the global attractor.

Configuration: N=48; strict rectangular 2/3 dealiasing; viscosities
0.20, 0.10, 0.05, 0.025; horizons 0.2, 0.4, 0.8, 1.6; cutoffs K=1,...,8;
tolerances 0.05, 0.10, 0.20; RK4 dt=0.005; observations every two steps.

Each pair shares all retained Fourier coefficients with |k|<=K. Initial
unresolved tails have equal prescribed L2 amplitude.

## Observable metrics

- Full state: normalized L2 norm of the difference vorticity field,
  ||omega_1(t)-omega_2(t)||_2 / max(||omega_1(0)||_2,||omega_2(0)||_2).
- Enstrophy and two spectral-band enstrophies: absolute difference divided
  by a fixed pair-specific scale computed from the two initial values.
- Normalization is fixed over time, avoiding a moving denominator that
  could conceal transient separation.

The full-state metric is not the difference between individual field norms.
Partial-observation cutoffs can be smaller while large unobserved
full-state differences remain. R_H=Lambda_full/Lambda_H is descriptive
only, when both cutoffs are finite and the denominator is positive.

## 2D spectral scale comparisons

The output reports the 99%-cumulative energy-spectrum wavenumber,
99%-cumulative enstrophy-spectrum wavenumber, and maximum-over-horizon high-mode energy and
enstrophy fractions above the tested cutoff. These are finite-grid
diagnostics, not theorem-level dissipation scales. They are the relevant
comparison family for this 2D programme; the 3D Kolmogorov energy-cascade
wavenumber is not used. Time-step and resolution refinement remain
necessary before interpreting viscosity trends.

## Monotonicity and sampling caveat

For the exact all-pairs definition, nested projections imply that D is
non-increasing in K, non-decreasing in T, and the cutoff is non-decreasing
as epsilon decreases. The current sampled ensembles are independently
generated at each K, so empirical maxima need not be monotone. A future
nested-pair protocol is needed before treating empirical monotonicity as a
strict consistency test.

## Outputs

- results/raw/NS2D-T03-E20.json
- SHA-256 sidecar
- results/raw/NS2D-T03-E20-summary.csv

Run:

    python experiments/NS2D-T03-E20/run_experiment.py
    pytest tests/test_ns2d_t03_e20.py

## Claim levels

- Definition: finite-horizon observable determining cutoff conditional on A
  and the declared metric.
- Numerical: empirical discovery and fresh-seed adversarial results for this
  finite Galerkin model.
- Theoretical, open: assumptions connecting uniform finite-horizon
  certificates, asymptotic determining modes, transient separation, and
  viscosity-dependent 2D dissipation scales.

No continuum/global-attractor certificate, viscosity-uniform estimate,
determining-modes theorem, or blow-up conclusion is established.
