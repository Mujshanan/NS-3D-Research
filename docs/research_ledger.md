# Research ledger

Last updated: 2026-12-14

## Evidence-status vocabulary
- **HISTORICAL_REPORTED** — stated in prior notes, but original execution artifacts are not available here.
- **NEW_ANALYTICAL_RECONSTRUCTION** — re-derived or encoded in this repository; not a numerical reproduction.
- **REPRODUCED** — independently rerun with inputs, code, environment, outputs, and validation checks retained.
- **PARTIALLY_REPRODUCED** — only a documented subset has been rerun.
- **NOT_REPRODUCED** — attempted and did not match.
- **UNRECOVERED** — prior artifacts or conventions are unavailable.
- **NEW_RESULT** — result first obtained in this repository.

## Historical experiment inventory

| Experiment | Historical report | Current repository status |
|---|---|---|
| NS3D-T01 | Eight-way Fourier triad partition; grids 8, 10, 12; seeds 17, 29; cutoffs 1.5, 2.5, 3.5; 4/4 unit tests; 12/12 physical-space comparisons; max discrepancy (2.740863092043355\times10^{-16}). | HISTORICAL_REPORTED; source and raw outputs UNRECOVERED |
| NS3D-T02 | (E_1=9), (D_2=46), (P(\theta)=-2\sin\theta); canonical phase values 0, -2, 0; reported (8^3) physical-space check gave -2 at (\pi/2). | Analytical law encoded and regression-tested here; physical-space check UNRECOVERED |
| NS3D-T03 | Open question: whether equal initial eight-pathway vectors can yield different stretching derivatives or future stretching. No completed theorem/counterexample. | OPEN; no result claimed |
| NS3D-T04 | Four matched-enstrophy geometries and proposed stretching-first diagnostics. | Historical summary only; raw arrays/scripts UNRECOVERED |

## NS3D-T02 — current record

- Status: NEW_ANALYTICAL_RECONSTRUCTION (analytic phase law only).
- Wavevectors recorded historically: (a=(1,0,0)), (b=(0,1,1)), (c=(-1,-1,-1)).
- Invariants: (E_1=9), (D_2=46).
- Phase-dependent stretching: (P(\theta)=-2\sin\theta).
- Canonical values: (P(0)=0), (P(\pi/2)=-2), (P(\pi)=0).
- Original Fourier coefficient convention: UNRECOVERED.
- Historical physical-space quadrature code and raw output: UNRECOVERED.
- Current test suite: CI passed on 2026-12-14 (GitHub Actions run #3, commit e62fb2bc3ea37fd9a5f8b621f2e5e3f1706e9c66). This validates packaging and the encoded analytical regression tests only; it does not validate the historical Fourier reconstruction or physical-space quadrature.

## Baseline audit — 2026-12-14

- Repository: https://github.com/Mujshanan/NS-3D-Research
- Default branch: main; visibility: public.
- Baseline commit: e62fb2bc3ea37fd9a5f8b621f2e5e3f1706e9c66.
- Initial structure includes project instructions, package metadata, T02 analytic module and runner, tests, research ledger, and a GitHub Actions pytest workflow.
- CI run #3 completed successfully. The workflow installed the editable package with the test extra and ran pytest.
- No numerical run artifact, environment manifest, raw output file, or SHA-256 run manifest is yet committed. The analytic runner has not been independently recorded as an execution artifact.
- Scope of the current green CI: software/package baseline and analytical formula regression only. It is not an independent derivation of the phase law.

## Provenance rule
Never overwrite a historical report with a new value. Add a dated reconstruction entry with source commit, configuration, environment, raw output path, and SHA-256 hashes. A new analytical unit test does not upgrade a historical numerical result to REPRODUCED.
