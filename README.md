# NS-3D-Research

A reconstruction-first research repository for experiments on three-dimensional
incompressible Navier–Stokes diagnostics, vorticity geometry, stretching, and
predictive sufficiency.

## Research principles
- Historical reports and new reproductions are kept separate.
- Every numerical result must be reproducible from versioned code and recorded inputs.
- Independent verification is distinct from repeating the same implementation.
- Finite-dimensional numerical evidence is not promoted to a continuum theorem.
- No claim of resolving the 3D Navier–Stokes regularity or blow-up problem is made.

## First milestone: NS3D-T02
The first increment encodes and tests the historical analytical phase law
(E_1=9), (D_2=46), and (P(\theta)=-2\sin\theta). The original Fourier
coefficient convention and physical-space quadrature implementation remain
unrecovered, so that part is deliberately not claimed as reproduced.

## Quick start
```bash
python -m pip install -e ".[test]"
pytest
python experiments/NS3D-T02/run_analytic.py
```

See [the research ledger](docs/research_ledger.md) and
[the T02 reconstruction protocol](experiments/NS3D-T02/README.md).
