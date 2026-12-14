# Research-agent instructions

## Non-negotiable evidence rules
- Separate historical reports from newly executed reproductions.
- Never label a result reproduced unless the code, inputs, environment, outputs, and checks are present.
- Preserve raw outputs; derived summaries must point to their source run.
- Record commit SHA, Python version, dependency versions, configuration, and SHA-256 hashes for every numerical run.
- Distinguish analytical identities, numerical observations, conditional arguments, and conjectures.
- Do not infer continuum conclusions from finite-resolution experiments.
- Do not claim a Navier–Stokes regularity or blow-up result from these diagnostics.

## Experiment rules
- Each experiment has a specification, implementation, tests, run outputs, and a status entry in `docs/research_ledger.md`.
- Independent checks must not merely call the implementation under test.
- If a historical formula or coefficient convention is missing, mark it unresolved. Do not guess.
- Numerical tolerances must be stated and justified.
- Failed, partial, and interrupted runs remain in the ledger.

## T02-specific rules
- The historical analytical record is (E_1=9), (D_2=46), and (P(\theta)=-2\sin\theta).
- Verify the phase values at (0,\pi/2,\pi).
- The original Fourier coefficient convention and raw physical-space quadrature script have not yet been recovered. Do not claim the independent physical-space check has been reproduced until that convention is reconstructed and the check is implemented independently.

## T01-specific rules
- The historical eight-way partition report does not preserve the original coefficient serialization or the exact low/high cutoff convention.
- Any new reconstruction must state its coefficient family, ordered slot convention, and cutoff inequality explicitly.
- Keep historical 12/12 comparisons and the reported 2.740863092043355e-16 discrepancy separate from new-run counts and discrepancies.
- Check the eight-bin sum against a separately evaluated unpartitioned triad sum, and check the total against a physical-space evaluator that does not call the spectral partition implementation.
- For a cubic product with componentwise Fourier support K, require 3K < N before treating the sampled zero mode as alias-safe; explicitly reject the Nyquist boundary.

## T03-specific rules
- The historical E15 run is recorded as running with no recovered final output; do not infer its missing observation times, state vectors, or solver configuration.
- A finite-sample predictive-diameter calculation is not a universal predictive-sufficiency theorem.
- Report exact representation equality separately from positive-tolerance pairwise-neighborhood diagnostics; the latter is not transitive.
- Enrichment monotonicity applies to exact matched-pair sets when the enriched representation preserves base coordinates unchanged. It does not prove that enrichment restores sufficiency at a target tolerance.
