# RIPS-E21-G — adjoint characterization of phase-conditioned fibres

## Purpose

E21-G extends E21-F by measuring the *linearized future sensor response* to perturbations that are invisible to the initial sensor layout. The first implementation milestone is the exact tangent of the existing RK4 time-discrete solver. Adjoint and fibre-restricted singular-value diagnostics are subsequent milestones and are not yet implemented.

## Model and discrete map

Reuse the E21-F / E21-C / NS2D-T03-E20 Fourier–Galerkin model without changing its solver or outputs:

- periodic forced 2D vorticity equation;
- Fourier–Galerkin truncation with the existing strict rectangular 2/3 dealiasing;
- (N=48);
- classical RK4 and the E21-F baseline timestep;
- same phase-specific sensor layouts and nullspace construction.

Let (Phi_h) denote one actual RK4 step, and (x_{n+1}=Phi_h(x_n)). The tangent implementation differentiates every RK4 stage, so it computes (DPhi_h(x_n)v_n), not a separately discretized continuous-time variational equation.

For the nonlinear spectral advection term
[
A(x)=mathcal F{u_x(x),partial_xomega(x)+u_y(x),partial_yomega(x)},
]
the directional derivative is
[
DA(x)[v]=mathcal F{u_x(v)partial_xomega(x)+u_x(x)partial_xv
+u_y(v)partial_yomega(x)+u_y(x)partial_yv}.
]
The tangent RHS includes this derivative, viscous damping, and the same dealiasing/zero-mode projection as the primal RHS. The forcing has zero derivative with respect to the state.

## Validation gates

1. RHS JVP versus a central finite difference of the primal RHS.
2. Multi-step RK4 tangent versus a central finite difference of the *same nonlinear RK4 map*.
3. Preservation of the dealiased, zero-mean state subspace.
4. Later: discrete adjoint transpose identity and independent directional-gradient finite differences.
5. Only after these pass: nullspace-restricted sensitivity, singular values, and nonlinear-versus-linearized sensor separation.

The discrete adjoint must be the transpose of the implemented time-discrete map. A continuous adjoint is not interchangeable unless its approximation error is explicitly measured.

## Planned fibre-restricted diagnostic

For a layout (	heta), let (N_\theta) be an orthonormal basis for the initial observation nullspace and (M_{T,0}=D\Phi_{h}^{n}(x_0)) the tangent propagator over the horizon. The terminal sensor sensitivity restricted to initially invisible directions is
[
B_{\theta,T}=DH_\theta(x_T)M_{T,0}N_\theta.
]
Its singular values characterize the largest and (when dimensionally meaningful) weakest first-order terminal sensor responses among unit initial hidden directions. This is a finite-dimensional local diagnostic, not a nonlinear all-pairs bound.

## Claim boundary

E21-G is a numerical sensitivity diagnostic for the declared finite-dimensional solver, sensor layouts, initial states, and horizon. It does not establish a continuum observability theorem, an all-pairs fibre bound, or a universal sensor-switching law. The current branch implements and tests the tangent-linear stage only; no adjoint or sensitivity result should be reported until its separate validation gates pass.
