# CMI-first application track

Status: **active research application; no CMI endpoint certificate has been constructed by this repository.**

This track runs alongside the domain-independent finite well-founded proof-carrying theorem. It does not wait for the generic theorem to finish, and it does not treat the generic theorem as evidence that the Navier–Stokes result is true.

## Exact target boundary

The OpenAI formalization repository states two forced Navier–Stokes breakdown results:

- Whole space R^3: there exist smooth initial data and forcing for which no global smooth solution with uniformly bounded kinetic energy exists.
- Periodic torus R^3/Z^3: there exist smooth periodic initial data and forcing for which no global smooth solution exists.

These are represented by CMIAlternative.wholeSpace and CMIAlternative.periodicTorus. The exact target propositions and hypotheses must be imported or transcribed from the frozen official problem formulation and paper before an endpoint certificate can be instantiated.

A certificate must contain the exact intended target proposition; the exact Lean formal statement; a kernel-checked proof of that formal statement; a proof that the formal statement implies the intended target; and pinned source identifiers and locators for both sides.

Source strings and digests are provenance metadata, not authentication. A status label in the audit ledger is never itself a proof.

## Parallel tracks

### A. Generic theorem (T1-T5)

GATTS/WellFoundedRecovery.lean proves global soundness by strong induction on a natural-number rank, assuming every dependency edge strictly decreases rank, the accepted set is dependency-closed, every accepted node has a proof-carrying local derivation, and each local formal statement corresponds to its intended target.

GATTS/RankCertificate.lean packages a kernel-checked rank. GATTS/RankChecker.lean checks every edge. GATTS/TopologicalProducer.lean proposes a ranking over the declared finite universe and accepts it only after the checker succeeds.

This is a theorem about the supplied graph and supplied witnesses. It does not certify that the graph faithfully represents the source proof.

### B. CMI source correspondence

The frozen comparison in SOURCE_AUDIT.md records two sampled discrepancies:

| Audit item | Manuscript | Pinned Lean declaration | Current disposition |
|---|---|---|---|
| Inverse estimate | m+4 input derivatives, (8.19) | m+5 input derivatives, norm_derivativeWord_inverse_le | discrepancy; implication unresolved |
| Pressure flux | velocity-only expression, (10.19), a.e. in time | exists_uniform_actual_pressure_flux_bound, different RHS with localized quantities, pointwise in time | discrepancy; implication unresolved |

These observations do not prove the manuscript estimate false, and do not establish that the final endpoint fails. The next task is to derive the exact implication required by the paper from the pinned Lean declarations and their hypotheses, or to produce an independently checked replacement proof.

### C. Independent evaluation

For every endpoint-relevant claim: freeze the manuscript revision and exact equation/lemma locator; freeze the Lean repository revision and declaration locator; extract the complete hypotheses and conclusions on both sides; establish equality or a correctly directed implication in Lean; trace actual consumers in the proof dependency graph; add a graph edge only with a source-derived justification witness; and rerun the global theorem on the resulting accepted, dependency-closed graph.

A mismatch in a sampled intermediate estimate triggers an audit. It does not automatically invalidate the endpoint unless the endpoint's dependency path is established.

## Graph status

The current benchmarkGraph is explicitly provisional. Its endpoint-to-estimate edges support invalidation regression tests only. They are not machine-extracted or mathematically justified dependencies and therefore do not discharge T2 for the OpenAI proof.

The topological producer currently checks the finite declared universe. Its success proves acyclicity/rank validity for the supplied graph, not completeness of the universe or correctness of its edges.

## Immediate acceptance criteria

- [ ] Build the new CMIApplication.lean interface under the repository's pinned Lean toolchain.
- [ ] Extract exact C and D target propositions, including all quantifiers, forcing regularity, initial data, and solution class.
- [ ] Rebuild the pinned upstream Lean project and independently check the exact declarations.
- [ ] Resolve the m+4/m+5 correspondence question.
- [ ] Resolve the pressure-flux expression correspondence question.
- [ ] Trace source-derived dependencies to the terminal C or D theorem.
- [ ] Instantiate an actual endpoint certificate with a kernel-checked formal proof and target implication.
- [ ] Only then report that an alternative is formally established by this project.

Until these conditions are met, the CMI endpoint status is **ABSTAIN / not established here**. This is a statement about this repository's evidence, not a verdict on the truth of the external result.
