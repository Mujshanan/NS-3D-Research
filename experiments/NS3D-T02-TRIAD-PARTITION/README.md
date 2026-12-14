# NS-3D-02 — Independent Triad Partition and Conditional Enstrophy Budget

## Provenance

The source implementation in `recovery/NS-3D-02-independent-triad-partition.py`
was supplied in this conversation from the former Deepnote notebook. It is
preserved as recovered source text. The original Deepnote runtime, notebook
metadata beyond the supplied title/description, and original execution output
were not retrieved.

The numerical record in `results/raw/NS-3D-02-reconstruction.json` is a new
independent execution of that supplied code/configuration. It must not be
misrepresented as an original Deepnote output.

## Experiment definition

The experiment constructs a real, divergence-free Fourier velocity field on
the periodic cube using a seeded Gaussian physical-space field, Fourier
projection, and spherical support `|k| <= KMAX`. It computes
`omega_hat = i k x u_hat` and
`S_hat = i(k tensor u_hat + u_hat tensor k)/2`.

The physical-space stretching is the grid mean of `omega . S omega`.
The independent ordered Fourier convolution sums
`omega_k . S_p omega_q` over `k+p+q=0`. Each ordered triad is assigned
one of eight slot labels in (vorticity k, strain p, vorticity q) order:
LLL, LLH, LHL, LHH, HLL, HLH, HHL, HHH.

The six reported groups pair the terms related by interchange of the two
vorticity slots. The four aggregates are:
- LL = LLL
- B = LLH_pair + LHL
- LH = LHH_pair + HLH
- HH = HHH

These are exact regroupings of the ordered triad sum, not inequalities.

## Reproduced configuration and result

Configuration: N=24, KMAX=3, KC=1.5, seed=20261205, nu=0.1.
The support contains 122 nonzero modes. Recomputed values:
- P physical = 1.7146801751722106e-5
- P triad = 1.7146801751722356e-5
- physical/triad discrepancy = 2.5072e-19
- eight-to-six discrepancy = 6.7763e-21
- six-to-four discrepancy = 0
- Hermitian residual = 0
- divergence residual = 1.7347e-18
- imaginary residual = 9.9262e-22
- E1 = 0.03754658948089765
- D2 = 0.5014746384046624
- |P|/(nu D2) = 0.00034192759590537014

The complete per-pattern counts and grouped contributions are recorded in
the raw JSON result.

## Critical interpretation: the conditional budget is not yet tested

The code computes a single-time snapshot ratio `|P|/(nu D2)`. It does not
compute `dE1/dt`, evolve the field, or test a time-integrated/conditional
enstrophy budget. For the Navier–Stokes enstrophy identity,

`dE1/dt = P - nu D2`,

a budget closure test requires a time derivative from a specified evolution
and consistent temporal/spatial discretization. Therefore this run verifies
the static Fourier/physical identity and exact pathway aggregation only.
The title's "conditional enstrophy budget" remains a follow-up obligation,
not a completed result.

## Claim boundary

This is a finite-dimensional identity and diagnostic test for one seeded
band-limited field and one cutoff. It does not establish universal pathway
inequalities, a regularity criterion, global regularity, or blow-up.


## Independent instantaneous enstrophy identity audit

The follow-on audit is implemented in `audit_enstrophy_identity.py`. It
reconstructs the physical-space gradients and Laplacian from the preserved
Fourier coefficients, then evaluates

`<omega . [(omega.grad)u - (u.grad)omega + nu Delta omega]>`

independently of the symmetric-strain expression and spectral `D2` value.
It separately checks:
- stretching work equals `P_phys = <omega . S omega>`;
- periodic transport work `<omega . (u.grad)omega>` vanishes;
- viscous work equals `-nu D2`;
- the direct RHS work equals `P_phys - nu D2`.

The script writes `results/raw/NS-3D-02-enstrophy-identity.json` and is
included in the GitHub Actions workflow and pytest regression suite.

This upgrades the static experiment to a checked **instantaneous spatial
enstrophy identity** for this snapshot. It still does not evolve the state or
numerically estimate a finite-time derivative, so it is not a time-integrated
conditional-budget test and does not establish a regularity criterion.
