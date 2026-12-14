# NS3D-T02 — Phase insufficiency counterexample

## Question
Do the two recorded scalar diagnostics (E_1) and (D_2) determine the
instantaneous stretching value within the tested finite-dimensional triad
family?

## Historical analytical record
The prior research ledger reports the triad wavevectors
[
a=(1,0,0),\quad b=(0,1,1),\quad c=(-1,-1,-1),
]
with phase law
[
E_1=9,\qquad D_2=46,\qquad P(\theta)=-2\sin\theta.
]
Thus the canonical phase values are (P(0)=0), (P(\pi/2)=-2), and
(P(\pi)=0), while (E_1,D_2) remain fixed.

## Reconstruction status
- The analytical phase law is encoded and tested in `src/ns3d/t02.py`.
- The historical record says an independent (8^3) physical-space quadrature
  returned (P=-2) at (\theta=\pi/2).
- The original Fourier coefficient convention, complete velocity/vorticity
  coefficients, and raw quadrature script are not currently recovered.
- Therefore the physical-space check is **historically reported, not yet
  independently reproduced** in this repository.

## Required next step
Recover or re-derive the exact real/complex Fourier coefficient convention
from the original derivation before implementing a second, independent
physical-space evaluation. The physical-space implementation must not call
the analytical `stretching()` function.

## Claim boundary
A successful finite-dimensional counterexample shows that these two recorded
scalar diagnostics do not determine instantaneous stretching in this tested
class. It is not a theorem about all Navier–Stokes states, and it is not a
regularity or blow-up result.
