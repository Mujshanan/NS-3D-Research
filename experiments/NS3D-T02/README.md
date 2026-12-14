# NS3D-T02 — Phase insufficiency counterexample

## Question

Do the two scalar diagnostics \(E_1\) and \(D_2\) determine instantaneous
vorticity stretching within this finite-dimensional, divergence-free Fourier
family?

## Fourier convention and explicit realization

Use the \(2\pi\)-periodic cube and the convention

\[
u(x)=\sum_{k\in K} U_k e^{i k\cdot x},
\qquad U_{-k}=\overline{U_k}.
\]

The three positive-mode wavevectors and velocity coefficients are

\[
\begin{array}{c|c}
k & U_k(\theta)\\\hline
(1,0,0) & e^{i\theta}(0,1,0)\\
(0,1,1) & (1,0,0)\\
(-1,-1,-1) & (1,-1,0)
\end{array}
\]

with negative-mode coefficients fixed by Hermitian conjugacy. Each mode is
divergence-free because \(k\cdot U_k=0\). The phase is applied only to the
\((1,0,0)\) mode.

For
\[
E_1=\frac12\langle|\omega|^2\rangle,\quad
D_2=\langle|\nabla\omega|^2\rangle,\quad
P=\langle\omega\cdot S\omega\rangle,\quad
S=\frac12(\nabla u+\nabla u^T),
\]
the three positive modes have squared vorticity amplitudes \(1,2,6\) and
squared wave numbers \(1,2,3\). Therefore
\[
E_1=1+2+6=9,\qquad
D_2=2(1\cdot1+2\cdot2+3\cdot6)=46.
\]

The twelve nonzero ordered triad terms in the Fourier convolution sum reduce to
\[
P(\theta)=i e^{i\theta}-i e^{-i\theta}=-2\sin\theta.
\]

This coefficient-level construction is an explicit new realization of the
historically reported wavevectors, invariants, and phase law. The original
historical script and its coefficient serialization remain unrecovered; this
work is therefore not labelled a byte-for-byte or source-level reproduction.

## Independent numerical check

- src/ns3d/t02.py evaluates the Fourier convolution sum for
  \(\langle\omega\cdot S\omega\rangle\).
- src/ns3d/t02_physical.py independently samples \(u\) and its derivatives on
  an \(8^3\) periodic grid, forms curl and strain in physical space, and
  averages \(\omega\cdot S\omega\). It does not call the Fourier stretching
  evaluator.
- experiments/NS3D-T02/run_reconstruction.py records environment metadata,
  source-file hashes, numerical outputs, and a SHA-256 digest under results/raw/.
- Run with python experiments/NS3D-T02/run_reconstruction.py.

## Claim boundary

The result is a finite-dimensional counterexample to the sufficiency of
\((E_1,D_2)\) for the instantaneous stretching target in this tested class.
It is not a theorem about all Navier–Stokes states, future-time prediction,
regularity, or blow-up.
