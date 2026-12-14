# RIPS-E21-E — complete sensor-grid phase-shift audit

Enumerates every distinct integer translation of each regular periodic lattice at fixed density: 4×4 has 144 offsets, 8×8 has 36, and 16×16 has 9.

Reuses the 24 E21-C pair definitions and trajectories; each pair is integrated once. The zero-offset grid must reproduce the E21-C endpoint envelope before phase analysis is accepted.

Run `pytest -q tests/test_rips_e21e.py` and `python experiments/RIPS-E21-E/run_experiment.py`.

Outputs: JSON, SHA-256 sidecar, 4,536-row pair-phase CSV and CI run ID under results/raw/.

Phase layouts are repeated observations of the same physical pairs, not independent trials. This is a finite-dimensional periodic-grid diagnostic, not an all-pairs or continuum certificate.
