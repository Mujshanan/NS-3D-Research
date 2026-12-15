# NS3D-T05 — N=48 RK4 time-step halving check

This is a new reconstruction time-discretization sensitivity check, not recovery
of the historical solver.

Baseline run:
- N=48, nu=0.1, dt=0.0005, T=0.25
- save_every=4, giving 126 snapshots at spacing 0.002
- cut-cell CKN ball weights with 12^3 subcell midpoint samples

Half-step run:
- N=48, nu=0.1, dt=0.00025, T=0.25
- save_every=8, preserving the same 126 physical snapshot times at spacing 0.002
- identical phase pair, spatial discretization, and CKN settings

Compare at common saved times:
- velocity-array relative L2 and Linfinity differences;
- energy, enstrophy, and cubic-moment histories;
- independent divergence, pressure-Poisson, and finite-difference momentum audits;
- C/D maxima and means, including local D grid refinement.

This separates RK4 time-integration sensitivity from the already-computed
every-other-snapshot trapezoidal quadrature check. It does not establish a
rigorous temporal error bound. The run is gated by a commit message containing
`[run-n48-dt-half]` on the research branch.
