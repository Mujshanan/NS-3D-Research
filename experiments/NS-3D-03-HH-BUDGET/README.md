# NS-3D-03 — HH Budget Cutoff and Initial-Field Robustness

This directory contains two deliberately separate protocols.

## Original replicated matrix

`run_diagnostic.py` runs the earlier 24-field matrix with unnormalized Gaussian velocity samples, eight (N,KMAX,KC) configurations, and three seeds each. Its output is `results/raw/NS-3D-03-hh-budget.json`.

## Unit-RMS predeclared follow-up

`run_unit_rms_followup.py` implements the subsequently supplied predeclared design:
- N=24; KMAX in {3,4,5}; KC in {1,2,3}; five seeds {11,23,37,53,71}.
- Only KC<KMAX combinations are evaluated: eight cutoff configurations and 40 fields (2 for KMAX=3, 3 each for KMAX=4 and 5; five seeds per configuration).
- Each velocity field is normalized to unit spatial RMS before vorticity and strain are computed.
- The full production is independently evaluated in physical and complete ordered-triad space; HHH is isolated using all three triad slots above KC.
- C_HH_required_eta0 = nu^3 |P_HHH|/(E1_H^2 E1), with nu=0.1.
- The HHH viscous ratio |P_HHH|/(nu D2_H) is also reported.

The follow-up writes a JSON record with SHA-256 sidecar and two CSV files: per-case rows and cutoff aggregates. GitHub Actions archives all three outputs.

## Normalization and conventions

The Fourier convention is `uh=fftn(u)/N^3`, inverse `ifftn(uh)*N^3`. Enstrophy and palinstrophy use spatial means, matching the supplied follow-up script. The high set is strictly |k|>KC; zero modes and modes outside the spherical KMAX support carry zero vorticity coefficients. Sparse triad enumeration excludes vorticity coefficients with magnitude <=1e-14, matching the supplied code.

## Claim boundary

This is a predeclared finite-sample diagnostic, not a fitted estimate or universal inequality. Unit-RMS normalization removes overall velocity-amplitude variation but does not remove variation in spectral shape, strain geometry, or high-mode enstrophy. The eight configuration summaries and their seed ranges describe only this 40-field sample. No continuum regularity, blow-up, or global-regularity conclusion follows.
