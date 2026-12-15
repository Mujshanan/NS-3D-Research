# RIPS-E21-G — adjoint characterization of phase-conditioned fibres

## Purpose

E21-G extends E21-F by measuring the linearized future sensor response to perturbations that are invisible to the initial sensor layout. It reuses the E21-F solver and preserves all E21-F source files and outputs.

## Model and discrete map

- Forced periodic 2D vorticity Fourier–Galerkin system.
- (N=48), strict rectangular 2/3 dealiasing.
- Classical RK4, with the E21-F baseline timestep.
- E21-F phase-specific sensor layouts and observation-nullspace construction.

Let (Phi_h) be one actual RK4 step. The tangent code differentiates every stage and computes (DPhi_h(x_n)v_n), not a separately discretized continuous-time variational equation.

For
[
A(x)=mathcal F{u_x(x)partial_xomega(x)+u_y(x)partial_yomega(x)},
]
the directional derivative is
[
DA(x)[v]=mathcal F{u_x(v)partial_xomega(x)+u_x(x)partial_xv
+u_y(v)partial_yomega(x)+u_y(x)partial_yv}.
]
The tangent RHS applies the same dealiasing and zero-mode projection as the primal RHS. The forcing derivative with respect to state is zero.

## Implemented components

1. Tangent RHS and exact stage-by-stage RK4 tangent propagation.
2. RHS adjoint under the Parseval inner product.
3. Reverse-mode adjoint of the actual RK4 computational graph.
4. Terminal sensor sampling adjoint.
5. Phase-specific initial observation-nullspace projector.
6. Matrix-free (BB^T) action for the restricted sensitivity operator.
7. Fully reorthogonalized Lanczos estimate of the largest restricted singular value.

The adjoint is not a continuous-time approximation. It reverses the same discrete RK4 graph used by the primal and tangent solvers.

## Validation gates

The tests compare:
- RHS tangent against central finite differences;
- multi-step RK4 tangent against central finite differences of the nonlinear RK4 map;
- RHS adjoint against the tangent transpose identity;
- one-step and multi-step discrete RK4 adjoints against tangent pairings and independent directional finite differences;
- sensor adjoint against the point-sampling pairing;
- phase-nullspace projection against initial sensor readings and idempotence;
- matrix-free restricted Gramian against an explicitly assembled small sensor-space matrix, including symmetry and positive-semidefiniteness.

The latest complete test run for the tangent/adjoint and matrix-free Lanczos implementation passed. The separate E21-G pilot workflow then executes the predeclared finite-horizon pilot and archives its JSON and SHA-256 sidecar.

## Fibre-restricted diagnostic

For layout (	heta), let (P_{ker H_	heta}) be the orthogonal projector onto the initial observation nullspace and (M_{T,0}=DPhi_h^n(x_0)) the discrete tangent propagator. Define
[
B_{	heta,T}=DH_	heta(x_T)M_{T,0}P_{ker H_	heta}.
]
The matrix-free sensor-space Gramian is
[
G_{	heta,T}=B_{	heta,T}B_{	heta,T}^{*}
=DH_	heta M_{T,0}P_{ker H_	heta}M_{T,0}^{*}
DH_	heta^{*}.
]
Its largest eigenvalue gives (sigma_{max}(B_{	heta,T})^2). The implementation estimates this eigenvalue without constructing the large state-space matrix.

The pilot additionally compares the tangent prediction for one finite-amplitude E21-F pair against its actual nonlinear terminal sensor separation. This is a single-pair diagnostic, not a uniform nonlinear error estimate.

## Claim boundary

E21-G is a finite-dimensional, finite-horizon numerical sensitivity diagnostic for the declared solver, sensor layout, initial state, and normalization. It does not establish a continuum observability theorem, an all-pairs fibre bound, or a universal sensor-switching law. No scientific conclusion should be drawn from the pilot until its archived output, convergence residual, and provenance are inspected.
