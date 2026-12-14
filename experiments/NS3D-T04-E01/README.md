# NS3D-T04-E01 — Inviscid swirl–stretch verification

## Classification

`EXACT_CONTINUUM_EULER_BENCHMARK`. This is a closed-form, smooth,
axisymmetric incompressible Euler solution with axial strain and solid-body
swirl. It is not a 3D Galerkin turbulence experiment.

## Velocity and exact identities

```
u_r     = -a*r/2
u_theta = Omega*exp(a*t)*r
u_z     = a*z
omega   = 2*Omega*exp(a*t)*e_z
```

The divergence vanishes. The vorticity equation is satisfied pointwise:
`D_t omega = a*omega = (omega dot grad)u`. The local stretching/enstrophy
production density is `a*|omega|^2 = 4*a*Omega^2*exp(2*a*t)`.

The pressure (up to a function of time) is

```
p = rho*Omega^2*exp(2*a*t)*r^2/2
    - rho*a^2*r^2/8 - rho*a^2*z^2/2 + C(t).
```

Its radial and axial gradients balance the independently evaluated
cylindrical material acceleration.

For a particle starting at (r0,z0),
`r=r0*exp(-a*t/2)` and `z=z0*exp(a*t)`. Thus its centrifugal-equivalent
quantity is `u_theta^2/r = Omega^2*r0*exp(3*a*t/2)`. At the fixed Eulerian radius `r=r0`, it is `Omega^2*r0*exp(2*a*t)`.
The fixed-radius and particle-following values therefore have different
time exponents; evaluating the Eulerian field at the particle current radius
would, correctly, give the same instantaneous value.

## Verification implementation

`run_verification.py` evaluates the exact field over a small radius/height
grid and several times. It checks divergence, all three Euler momentum
components against the pressure gradient, material vorticity transport
against vortex stretching, enstrophy production, and the particle-radius
centrifugal identity. The acceleration and pressure-gradient expressions
are evaluated through separate formulas.

Run locally:

```bash
python experiments/NS3D-T04-E01/run_verification.py
pytest tests/test_ns3d_t04_e01.py
```

The runner writes a JSON result and SHA-256 sidecar under `results/raw/`.

## Claim boundary

The exact solution is smooth for every finite time. This benchmark contains
no viscosity, Galerkin truncation, turbulence, or finite-time singularity.
It is a verification case for cylindrical-coordinate and vorticity-stretching
implementations, not evidence for or against a general 3D regularity claim.
