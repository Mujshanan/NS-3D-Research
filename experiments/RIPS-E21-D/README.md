# RIPS-E21-D — spatial structure and sampling aliasing

Frozen follow-up diagnostic to E21-C. It reconstructs the same 24 pairs and 81-sample trajectories, checks that the E21-C primary endpoint is reproduced within the preregistered envelope, and measures full-grid separation, unresolved spectral energy and the sampled high-pass contribution for the 16/64/256 sensor grids.

Run:

    pytest -q tests/test_rips_e21d.py
    python experiments/RIPS-E21-D/run_experiment.py

Outputs: JSON, SHA-256 sidecar, 72-row pair-resolution CSV and CI run ID under results/raw/.

This does not alter E21-C classifications and is not an all-pairs or continuum certificate.
