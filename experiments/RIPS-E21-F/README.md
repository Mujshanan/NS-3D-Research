# RIPS-E21-F — phase-conditioned observation fibres

E21-F corrects E21-E's initial-visibility confound by generating each pair inside the nullspace of the exact translated sensor operator being tested. Each phase gets its own independently generated pair; states differ across phases, so this is not a causal phase-only comparison.

- 189 periodic sensor layouts across 4×4, 8×8 and 16×16 grids.
- 24 viscosity/seed/amplitude template strata per layout.
- 4,536 phase-conditioned pairs, all checked for initial sensor mismatch <=1e-10.
- Fixed N=48, T=0.8, baseline dt=0.005, sample interval 0.01.
- 48 predeclared timestep-refinement pairs.

Run `pytest -q tests/test_rips_e21f.py` then `python experiments/RIPS-E21-F/run_experiment.py`.

Outputs: JSON, SHA-256 sidecar, pair-phase CSV, refinement CSV and CI run ID under results/raw/.
