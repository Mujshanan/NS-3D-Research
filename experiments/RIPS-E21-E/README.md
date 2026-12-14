# RIPS-E21-E — sensor-grid phase-shift audit

Complete periodic phase sweep for the E21-C 24-pair family. Every pair is integrated once; the saved trajectories are evaluated on every distinct integer translation of each regular sensor grid.

- 16 sensors: 144 phases per pair.
- 64 sensors: 36 phases per pair.
- 256 sensors: 9 phases per pair.
- 189 phase layouts per pair; 4,536 pair-phase rows total.

Important: only the unshifted phase is guaranteed to have zero initial sensor mismatch. Translated layouts record their own initial mismatch and subsequent maximum positive growth. Do not interpret their endpoint values as fibre-sufficiency pass/fail results.

Run:

    pytest -q tests/test_rips_e21e.py
    python experiments/RIPS-E21-E/run_experiment.py

Outputs are written under results/raw/.
