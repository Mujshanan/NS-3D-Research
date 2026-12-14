# RIPS-E21-C — nested observation-resolution study

The frozen design is in docs/RIPS-E21-C-preregistered-resolution-protocol.md.

## Run

    python experiments/RIPS-E21-C/run_experiment.py
    pytest tests/test_rips_e21c.py

## Design

- Forced periodic 2D vorticity Fourier-Galerkin model, N=48; strict rectangular two-thirds dealiasing; RK4.
- Six fresh seeds (111–666), two viscosities, and two perturbation levels: 24 distinct state pairs.
- Each pair is constructed in the nullspace of the densest 16×16 observation grid.
- The exact same pair trajectory is evaluated on nested 4×4, 8×8, and 16×16 grids (16, 64, and 256 sensors).
- Baseline dt=0.005 / sample interval 0.01; seed-111 refinement subset dt=0.0025 / sample interval 0.005.
- Fixed base-state RMS denominator and epsilon_sensor=0.01.

## Outputs

- results/raw/RIPS-E21-C.json
- results/raw/RIPS-E21-C.json.sha256
- results/raw/RIPS-E21-C-baseline.csv (72 rows)
- results/raw/RIPS-E21-C-refined.csv (12 rows)

The normalized discrete RMS endpoint is not assumed to be monotone in sensor count.
Sampled passes do not certify the all-pairs fibre supremum. No continuum or 3D
conclusion follows.
