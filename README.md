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

## Current milestones

### NS3D-T02 — phase-insufficiency reconstruction
An explicit finite Fourier realization reproduces the recorded invariants
(E1=9), (D2=46), and phase law P(θ)=-2 sin(θ), with an independent physical-space
quadrature check. The original historical coefficient convention remains
unrecovered. See [T02 protocol](experiments/NS3D-T02/README.md).

### NS3D-T01 — eight-way triad partition
A new deterministic reconstruction of the ordered LLL/LLH/LHL/LHH/HLL/HLH/HHL/HHH
partition passed CI, including an independent physical-space stretching
evaluator and aliasing boundary checks. The 18-case matrix had maximum
spectral/physical discrepancy 3.17e-12. This is not a recovery of the
historical Deepnote artifacts. See
[T01 protocol](experiments/NS3D-T01/README.md).

### NS3D-T03 — predictive sufficiency
A finite-sample diagnostic now measures future-observable spread among states
with matching retained representations and checks the matched-pair monotonicity
of representation enrichment. It is a data diagnostic, not a Navier–Stokes
solver or a continuum theorem. The historical E15 run remains unrecovered.
See [the T03 protocol](experiments/NS3D-T03/README.md) and
[the predictive-sufficiency definitions](docs/predictive_sufficiency.md).

### NS2D-T03-E18 — 2D enstrophy-bound sharpness\nA separate finite-dimensional 2D Fourier–Galerkin study compares trajectories with identical retained low modes and equal-norm unresolved tails. It records finite-horizon enstrophy ambiguity and one timestep-refinement check; no continuum-attractor claim is made. See [the E18 protocol](experiments/NS2D-T03-E18/README.md).\n\n## Quick start
```bash
python -m pip install -e ".[test]"
pytest
python experiments/NS3D-T02/run_reconstruction.py
python experiments/NS3D-T01/run_reconstruction.py
```

See the [research ledger](docs/research_ledger.md) for evidence status.

## Quick start
```bash
python -m pip install -e ".[test]"
pytest
python experiments/NS3D-T02/run_reconstruction.py
python experiments/NS3D-T01/run_reconstruction.py
```

See the [research ledger](docs/research_ledger.md) for evidence status.
