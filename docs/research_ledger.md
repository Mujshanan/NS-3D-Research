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
| NS3D-T01 | Eight-way Fourier triad partition; grids 8, 10, 12; seeds 17, 29; cutoffs 1.5, 2.5, 3.5; 4/4 unit tests; 12/12 physical-space comparisons; max discrepancy (2.740863092043355\times10^{-16}). | HISTORICAL_REPORTED; original source and raw outputs UNRECOVERED |
| NS3D-T02 | (E_1=9), (D_2=46), (P(\theta)=-2\sin\theta); canonical phase values 0, -2, 0; reported (8^3) physical-space check gave -2 at (\pi/2). | NEW_RESULT: an explicit independent Fourier realization reproduces the invariants and phase law; independent 8^3 physical-space quadrature agrees to 4.45e-16. Original historical source convention remains UNRECOVERED. |
| NS3D-T03 | Open question: whether equal initial eight-pathway vectors can yield different stretching derivatives or future stretching. No completed theorem/counterexample. | OPEN; no result claimed |
| NS3D-T04 | Four matched-enstrophy geometries and proposed stretching-first diagnostics. | Historical summary only; raw arrays/scripts UNRECOVERED |

## NS3D-T02 — coefficient-level reconstruction

### Explicit field

Use the 2π-periodic cube and
\[
u(x)=\sum_{k\in K}U_ke^{ik\cdot x},\qquad U_{-k}=\overline{U_k}.
\]
The positive-mode coefficients are:
- k=(1,0,0): U_k(θ)=e^{iθ}(0,1,0)
- k=(0,1,1): U_k=(1,0,0)
- k=(-1,-1,-1): U_k=(1,-1,0)

Every mode satisfies k·U_k=0. Hermitian negative modes make u real. The phase acts only on the first mode.

The three positive modes have squared vorticity amplitudes 1, 2, 6 and squared wavenumbers 1, 2, 3. Hence:
\[
E_1=\tfrac12\langle|\omega|^2\rangle=1+2+6=9,
\]
\[
D_2=\langle|\nabla\omega|^2\rangle
=2(1\cdot1+2\cdot2+3\cdot6)=46.
\]
The twelve nonzero ordered Fourier triad terms sum to
\[
P(θ)=i e^{iθ}-i e^{-iθ}=-2\sin θ.
\]

### Executed reconstruction

- Classification: NEW_RESULT — independently specified coefficient-level realization; not claimed to recover the old script.
- Code commit: 71ee48f87156318e6ea9e3ee21a5afed131b848d.
- GitHub Actions run #11: successful; pytest 13 passed; numerical reconstruction step succeeded; raw artifact uploaded.
- Run URL: https://github.com/Mujshanan/NS-3D-Research/actions/runs/49352386501
- Runtime: Python 3.11.18, NumPy 2.4.6.
- Physical-space quadrature: 8×8×8 periodic grid.
- Tested phases: 0, π/7, π/2, π.
- E1=9 and D2=46 at every phase.
- At π/2, spectral P=-2.0 and physical-space P=-2.0000000000000004.
- Maximum spectral/physical absolute discrepancy across the four phases: 4.440892098500626e-16.
- Maximum divergence and reality residuals: exactly 0.0 in the recorded run.
- Raw output: results/raw/NS3D-T02-reconstruction.json.
- Raw output SHA-256: ee08e15eada9205c4a81f3e8d2a31251aea738cde2d8205000f287c6bbf8f7fb.
- Source hashes are embedded in the raw JSON. The GitHub Actions artifact is NS3D-T02-reconstruction (artifact ID 16791976412; expiry 2027-03-14).

### Claim boundary

This new realization independently demonstrates, within this explicitly defined finite-dimensional divergence-free Fourier class, that (E1,D2)=(9,46) does not determine instantaneous stretching. It reproduces the historical mathematical statement and the reported 8³ physical-space value, but it does not establish that the original historical code used these exact coefficients. The original Deepnote script and coefficient convention remain UNRECOVERED. No continuum regularity, future-time predictive sufficiency, or blow-up conclusion follows.

## Baseline audit — 2026-12-14

- Repository: https://github.com/Mujshanan/NS-3D-Research
- Default branch: main; visibility: public.
- Baseline commit: e62fb2bc3ea37fd9a5f8b621f2e5e3f1706e9c66.
- Initial structure included project instructions, package metadata, T02 module and runner, tests, research ledger, and GitHub Actions pytest workflow.
- Baseline CI run #3 passed packaging and the original analytical regression tests only.

## Provenance rule

Never overwrite a historical report with a new value. Add a dated reconstruction entry with source commit, configuration, environment, raw output path, and SHA-256 hashes. A new analytical unit test does not upgrade a historical numerical result to REPRODUCED.
