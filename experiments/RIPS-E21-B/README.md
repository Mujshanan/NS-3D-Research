# RIPS-E21-B — confirmatory sparse-observation/coupling experiment

The frozen protocol is in docs/RIPS-E21-B-preregistered-coupling-protocol.md.
E21-A is exploratory and is not part of the confirmatory sample.

## Run
    python experiments/RIPS-E21-B/run_experiment.py
    pytest tests/test_rips_e21b.py

## Design
- N=48 forced periodic 2D vorticity Fourier-Galerkin model.
- Strict rectangular two-thirds dealiasing and RK4.
- Fresh seeds 101, 202, 303; viscosities 0.10, 0.05; perturbations 10%, 20%.
- Two 16-point sensor layouts, reported separately.
- Horizon T=0.8; primary tolerance 0.01 in fixed base-state RMS normalization.
- Companion radial Fourier coupling diagnostic at K=8.
- Timestep refinement dt=0.0025 and sample interval 0.005 for seed 101 cases.

The coupling diagnostic is not an error bound. Sampled passes do not certify
the all-pairs observation-fibre supremum. No continuum or 3D conclusion follows.

## Outputs
- results/raw/RIPS-E21-B.json
- results/raw/RIPS-E21-B.json.sha256
- results/raw/RIPS-E21-B-baseline.csv
- results/raw/RIPS-E21-B-refined.csv
