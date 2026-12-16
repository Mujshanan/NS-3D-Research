# GATTS-CMI

A standalone Lean 4 project for dependency-aware certification of mathematical proofs, initially benchmarked against proof-correspondence issues in the three-dimensional incompressible Navier--Stokes forced blow-up literature.

## Scope

This project formalizes a small, general proof-obligation and certificate-transfer kernel. It does **not** formalize the Navier--Stokes equations, prove either disputed PDE estimate, or claim a resolution of a Clay Millennium problem.

The first benchmark records two distinct correspondence cases:

1. The manuscript's Lemma 8.6 inverse estimate is stated with an `m+4`-derivative input, while the cited upstream Lean estimate is reported with an `m+5`-derivative input. The latter may be useful for a downstream smoothness argument, but it is not definitionally the same proposition.
2. The manuscript's pressure-flux estimate and the upstream Lean route have different forms. A separate companion Lean proof is reported to target the velocity-only manuscript estimate. Its exact hypotheses, source revision, and independent replay must be audited before marking it fully certified.

These are benchmark metadata and audit targets, not assertions that the overall mathematical construction is false.

## Formal core

`GATTS/Obligations.lean` contains:

- typed obligation identifiers;
- dependency edges oriented `(dependent, prerequisite)`;
- inductive downstream invalidation closure;
- conservative dispositions (`inherited`, `recertified`, `withdrawn`, `abstain`);
- certificates that separate a formal theorem from its semantic correspondence;
- accepted-graph soundness and dependency-closure predicates;
- selective recovery: unaffected obligations retain old certificates, while invalidated obligations require replacement certificates;
- soundness of the recovered certificate graph, conditional on sound old and replacement proof sources;
- invalidation propagation and benchmark regression examples.

The soundness theorem is conditional: it requires a certificate for each accepted obligation. It does not manufacture proofs or establish correspondence automatically.

## Build

Requires Lean 4.19.0 and Lake.

```bash
cd formalization/GATTS-CMI
lake build
lake exe gatts_cmi
```

## Current verification status

The source is newly authored and **has not yet been compiled in this environment**. Do not describe it as compiler-verified until `lake build` succeeds in CI or a local Lean 4.19.0 environment and the resulting commit is recorded.

## Next milestones

1. Add a GitHub Actions workflow running `lake build`.
2. Pin the upstream manuscript and Lean source revisions used by the benchmark.
3. Extract exact propositions and hypotheses for both estimates.
4. Formalize implication/entailment checks between source and formal statements.
5. Strengthen selective recovery with proof-carrying dependency witnesses and executable finite-graph closure.
5. Add explicit proof-object provenance and a checked replacement-certificate path.
6. Add regression tests for stale workers, changed hypotheses, dependency cycles, corrupted provenance, and full-recomputation comparison.
7. Evaluate novelty against incremental proof maintenance, proof-carrying computation, build-system invalidation, and formal autoformalization literature.
