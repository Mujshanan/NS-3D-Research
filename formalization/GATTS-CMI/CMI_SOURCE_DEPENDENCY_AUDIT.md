# CMI source dependency audit

Frozen upstream revision: `openai/NavierStokesAndEuler` at `f9e8bc5b38b6e212696e8a30e3e91517af887bbd`.

## Exact terminal declarations

The public adapter module is `NavierStokes/ComparatorSolution.lean`.

- C: `NavierStokes.Comparator.navier_stokes_breakdown_R3`.
- D: `NavierStokes.Comparator.navier_stokes_breakdown_periodic`.

Both declarations have the same logical shape: for every positive viscosity, there exist admissible initial data and forcing, and no global solution exists in the corresponding comparator solution class. The exact quantifier and predicate shape is represented abstractly by `CMIEndpointTarget` in `GATTS/CMIApplication.lean`. A concrete model must instantiate the definitions from the pinned comparator source; the abstract interface alone is not an endpoint proof.

## Whole-space path (C): source-observed call chain

1. `NavierStokes/ComparatorSolution.lean`: the endpoint adapter calls `ComparatorBridge.navier_stokes_breakdown_R3`.
2. `NavierStokes/ComparatorR3Theorem.lean`: `ComparatorBridge.navier_stokes_breakdown_R3` obtains `NavierStokesR3.theorem_1_1` and applies `NavierStokesR3.comparator_of_breakdown`.
3. `NavierStokes/R3/Theorem.lean`: `NavierStokesR3.theorem_1_1` obtains the actual selected candidate with `ActualCandidate.selected_candidate_one_with_initial_rest`, rescales it to each positive viscosity, and derives nonexistence of a global finite-energy solution using `normalized_global_solution` and `no_global_solution_one`.
4. `NavierStokes/R3/ComparatorBridge.lean`: `comparator_of_breakdown` translates the paper's candidate into the exact comparator existential statement. `forceConditionDecay_of_compact` proves the forcing decay requirement, while `globalSolutionOfComparator` maps any hypothetical comparator solution back to the paper's global finite-energy solution class.
5. `NavierStokes/R3FiniteEnergyComparison.lean`: `compact_candidate_excludes_global_solution` uses the whole-space uniqueness theorem on compact time slabs to contradict the candidate's unbounded speed.
6. `NavierStokes/R3ActualCandidate.lean` and `NavierStokes/ActualCandidateAssembly.lean`: the selected compact candidate is extracted from the actual assembly, rather than assumed as an abstract candidate.

## Periodic path (D): source-observed call chain

1. `NavierStokes/ComparatorSolution.lean`: the endpoint adapter calls `ComparatorBridge.navier_stokes_breakdown_periodic`.
2. `NavierStokes/ComparatorTheorem.lean`: the bridge theorem obtains `PeriodicPaper.periodic_corollary` and applies `option_D_of_paper_candidate`.
3. `NavierStokes/PeriodicPaperTheorem.lean`: `PeriodicPaper.periodic_corollary` constructs the periodic candidate from the whole-space candidate using periodization and the periodic candidate properties. Its candidate excludes global smooth periodic solutions through `PeriodicViscosity.excludes_global_solution`.
4. `NavierStokes/PeriodicPaperComparator.lean`: `option_D_of_paper_candidate` translates the periodic candidate into the exact comparator statement. It derives all force derivative decay bounds from smoothness, periodicity, and compact future-time support via `CandidateConsequences.futureJet_decay`; a hypothetical comparator solution is converted to `PeriodicPaper.GlobalSmoothSolution`.
5. `NavierStokes/MaximalLifespan.lean` and `NavierStokes/PeriodicViscosity.lean`: the maximal-lifespan and viscosity comparison arguments exclude global smooth periodic solutions for the constructed candidate.

## Edge status and what is not yet proved here

The chains above are source-observed call/declaration dependencies, reconstructed from pinned source files. They are not yet imported as Lean proof objects into this repository, and this document is not a proof of source-to-target correspondence. Do not mark them as fully certified T2 edges yet.

Three separate checks remain:

- **Declaration correspondence:** verify in Lean that the exact imported upstream declaration type is the intended target type represented by `CMIEndpointTarget` for a concrete `CMIProblemModel`.
- **Proof dependency completeness:** extract the transitive declarations and their actual uses from the pinned build, including the selected candidate assembly and all analytic lemmas on each endpoint path. Import lists and theorem calls are not a substitute for a complete proof dependency graph.
- **Independent build/kernel audit:** rebuild the frozen upstream project and independently check the endpoint declarations and their axiom lists. The upstream `formalization.yaml` reports `sorry_count: 0` for both endpoint declarations and lists only `propext`, `Classical.choice`, and `Quot.sound`; this metadata must be independently checked rather than trusted as proof.

## Previously sampled correspondence discrepancies

The inverse-estimate m+4/m+5 and pressure-flux RHS/quantifier observations remain audit flags. They must now be traced against the concrete C and D dependency paths above. Until that trace is completed, they are neither established blockers nor cleared discrepancies.

## Current verdict

- Generic T5 theorem and CMI model-specialized certificate interface: Lean 4.19 build passed on commit `d280bd42ec1e11f8081fa53e4d6eb9560462d25e`. Both the GATTS-CMI Lean workflow and repository tests completed successfully on that commit.
- CMI endpoint target shape: represented abstractly in `CMIEndpointTarget`; not yet instantiated with the upstream comparator definitions.
- C and D source paths: source-observed and documented, not yet imported as machine-checked T2 edge certificates in this repository.
- CMI endpoint certificate: not instantiated here.
- This repository therefore does not claim an independent proof of either C or D. Its status remains `ABSTAIN / not established here`.

## Direct consumer trace of the pressure-flux discrepancy

The pressure-flux bound is directly on the whole-space (C) proof path:

- `NavierStokes/R3/WholeSpaceUniqueness.lean` imports `NavierStokes.R3.PressureFlux`.
- In `classical_uniqueness_on_Icc`, the proof constructs `PressureRecovery.Hypotheses`, then calls `PressureFlux.exists_uniform_actual_pressure_flux_bound` to obtain `hpressure`.
- That bound is passed into `WholeSpaceComparisonClosure.eq_of_pressure_flux_bound`.
- `NavierStokes/R3FiniteEnergyComparison.lean` calls `WholeSpaceUniqueness.classical_uniqueness_on_Icc` from `compact_candidate_excludes_global_solution`.
- `NavierStokes/R3/ComparatorBridge.lean` calls `compact_candidate_excludes_global_solution` to rule out a hypothetical comparator solution.
- `NavierStokes/ComparatorR3Theorem.lean` calls `NavierStokesR3.comparator_of_breakdown`, and the endpoint adapter calls that bridge theorem.

Therefore the pressure-flux correspondence is **endpoint-path relevant to C**, not merely an unrelated intermediate estimate. It is still not shown to be fatal: the Lean theorem may prove a sufficient bound with a different RHS, but the precise implication to the paper's stated estimate and the downstream closure hypothesis must be checked.

The D path instead uses `PeriodicPaper.periodic_corollary` and `PeriodicViscosity.excludes_global_solution`, with periodic uniqueness. The inspected D bridge does not call the whole-space pressure-flux estimate.

## Direct consumer trace of the inverse-estimate discrepancy

The pinned `ParametricTorusInverse.mixedJet_inverse_bound` explicitly assumes input torus derivative bounds through `w.length + 5`. The paper's Lemma 8.6 statement records an m+4 bound. This is a genuine statement-level mismatch for that named estimate. The current audit has **not yet established whether this exact declaration is consumed by the selected candidate assembly on the C path, the periodic transfer on the D path, both, or neither**. Do not infer endpoint impact solely from the file's presence in the repository. The next step is a transitive declaration-use trace from `ActualCandidateAssembly.selected_witness` and the construction theorem imports.


## Follow-up reconstruction: pressure-flux estimate and inverse-jet loss

Frozen upstream revision remains `openai/NavierStokesAndEuler@f9e8bc5b38b6e212696e8a30e3e91517af887bbd`.

### Pressure flux: the Lean estimate is directly sufficient for its closure

The pressure-flux theorem consumed by the C path is:

`NavierStokesR3.PressureFlux.exists_uniform_actual_pressure_flux_bound`.

Its conclusion is uniform in (R\geq 1) and (t\in(0,T)), with a single nonnegative constant (C_P), and has the exact envelope

`(B^(1/2)+1) * (A/R + 1/R^2) + R^(-7/4) * B^(3/4)`,

where (A) is the localized dissipation root and (B) the cutoff (L^6) norm. The theorem's hypotheses are the pressure-recovery package (H), plus uniform (L^2) control of (u-v), uniform (L^3) control of (u), and uniform (L^1) control of the tensor difference.

The consumer chain is now checked at theorem-body level:

1. `WholeSpaceUniqueness.classical_uniqueness_on_Icc` constructs (H) from smoothness, divergence-free conditions, equality of the Navier–Stokes residuals, and the finite-energy bounds.
2. It derives the uniform constants (M,U,G_0), calls `exists_uniform_actual_pressure_flux_bound`, and obtains `hpressure`.
3. It passes that bound directly to `WholeSpaceComparisonClosure.eq_of_pressure_flux_bound`.
4. The closure defines `pressureEnvelope` with exactly the same (A,B,R) expression. It combines this pressure term with its localized Sobolev estimate (B\leq C(A+M/R)), the energy balance, and the other flux estimates.

**Revised assessment:** the Lean pressure-flux bound does not reproduce manuscript equation (10.19), so a statement-level correspondence discrepancy remains. However, the C proof does not need to derive equation (10.19): its downstream closure explicitly consumes the different Lean envelope and proves the comparison conclusion from that envelope. Thus the RHS mismatch is **not, by itself, a missing implication or a demonstrated blocker** in the formal C path. The remaining audit is to independently inspect the pressure-recovery/commutator derivation and confirm its assumptions are discharged without hidden strengthening; the source-level consumer and exact closure interface are now established.

### Inverse estimate: five-derivative loss is used in shared downstream estimates; endpoint impact still open

At the pinned revision:

- `SmoothFamilyTorusInverse.norm_derivativeWord_inverse_le` assumes input torus derivatives through `w.length + 5`.
- `SmoothFamilyTorusInverse.mixedJet_inverse_bound` likewise uses `w.length + 5`.
- `SmoothFamilyTorusInverse.inverse_finiteJets` states the full-jet loss `n + 5`.
- `GaugeAliasDecay.familyInverse_finiteJets_fiber` directly consumes `inverse_finiteJets`, and `sourceJet_finiteJets_fiber` iterates that estimate to obtain higher source-jet bounds.
- The same `inverse_finiteJets` result is also consumed in `UniformFourierAlias`, `VariableGaugeMean`, and `PhysicalMeanDomain`.

This confirms the five-derivative loss is not merely an unused theorem declaration: it supports shared Fourier-inverse and gauge/mean regularity machinery. The selected candidate assembly imports `ActualCandidateConstruction`, which in turn imports `CycleStateCoherence`, `ActualInitialMeanEquation`, `ActualMeanPhysicalData`, and `ActualMeanStageData`; those are plausible routes into the gauge/mean machinery. **The transitive declaration-use path from these imports to `ActualCandidateAssembly.selected_witness` has not yet been completed**, so no C or D endpoint attribution is made.

The manuscript's Lemma 8.6 records an (m+4) estimate, whereas the cited Lean inverse theorem uses (m+5). This is a genuine named-statement mismatch, but it is not yet established that the two statements have identical hypotheses, output norms, or intended role. Nor is it established whether the endpoint proof actually depends on the stronger (m+5) input regularity. The next check is to trace the exact theorem consumers through the actual selected assembly and compare the full paper and Lean theorem statements, not just the derivative indices.

### Updated status

- **C pressure-flux consumer and closure:** traced at theorem-body level; Lean envelope is directly accepted by the closure. Manuscript-equation correspondence remains a documentation/independent-derivation audit, not a demonstrated C-path gap.
- **Inverse (m+4/m+5):** exact Lean use in shared inverse/gauge machinery established; path to the selected candidate and C/D endpoints remains unclassified.
- **Endpoint certificates:** still not instantiated. No independent CMI proof is claimed.


## Further pressure-recovery audit

The pressure identity itself was inspected, not just its consumer.

- `PressureRecovery.Hypotheses` contains precisely: positive (T); smoothness of (u,v,p,q) on the closed slab; divergence-free conditions for both velocities; equality of their Navier–Stokes residuals on interior times; and uniform finite-energy bounds for both velocities.
- `PressureRecovery.gradient_recovery_complex` derives the pressure-gradient pairing from the conservative equation, time-test uniqueness, and the canonical Riesz-pairing representation.
- `ActualPressureFlux.pressure_flux_eq_canonical` invokes that gradient recovery and the divergence-free difference identity to identify the physical compactly tested pressure flux with the canonical pressure pairing.
- `PressureFlux.exists_uniform_actual_pressure_flux_bound` then combines that identity with the localized Riesz-test Sobolev estimate, localized tensor-difference bound, and commutator estimate.

No separate pressure normalization or independent pressure-flux hypothesis appears in this chain. The theorem receives exactly the comparison package (H) plus the uniform (L^2/L^3/L^1) bounds that `WholeSpaceUniqueness.classical_uniqueness_on_Icc` derives before calling it.

This strengthens the earlier conclusion: the C path has an internally closed formal pressure estimate. Its difference from manuscript equation (10.19) remains a paper-to-code correspondence issue, but it is not a missing estimate in the Lean closure as written.

## Refined inverse-jet use trace

The exact five-derivative estimate is consumed in the following shared route:

1. `SmoothFamilyTorusInverse.inverse_finiteJets` derives an (n+5)-to-(n) full-jet bound from the torus Fourier inverse estimate.
2. `UniformFourierAlias.realInverse_finiteJets` transports this to real-valued source families.
3. `PhysicalMeanDomain.meanClass_temporalInverse` and `VariableGaugeMean.meanClass_temporalInverse_moving` use that result to propagate temporal inverse mean classes. The moving version localizes to a fiber and requires source bounds through (m+5).
4. `VariableGaugeMean.meanClass_desiredIncrement(_moving)` uses those temporal-inverse estimates to obtain the desired-increment mean class; `GaugeAliasDecay` has downstream temporal-source/axial-difference estimates based on these mean-class results.

The selected candidate construction imports `CycleStateCoherence`, which imports `GaugeStateCoherence`, which imports `VariableGaugeMean`. This establishes that the shared mean/gauge machinery is in the construction's transitive module environment. It does **not** yet establish that the particular quantitative mean-class theorem above is invoked in the proof of `ActualCandidateAssembly.selected_witness`; a module import alone is not a theorem-use edge. A code-search audit found the temporal-inverse mean-class declarations and their local consumers, but no direct external use of `meanClass_temporalInverse_moving` by the selected assembly. Therefore the (m+5) discrepancy remains unclassified for C/D endpoint dependency impact.

A further comparison is needed between the exact manuscript Lemma 8.6 and the exact Lean full-jet theorem: hypotheses, parameter derivatives, norms, fiber domains, and quantifier order must match before the numerical (+4/+5) difference can be called a direct contradiction. Do not silently replace the Lean (m+5) assumption with (m+4).


## Where the extra inverse derivative enters

The (+5) can now be localized to two explicit analytic steps in the pinned Lean source:

1. `TorusInverse.inverse_derivativeWord_bound` bounds an output derivative word of length (m) by `coeffSeminorm (m + 1)`. The extra (+1) comes from the multiplier estimate `norm_multiplier_le`: the directional Fourier inverse multiplier is bounded by a constant times the frequency weight, so the inverse is treated as losing one derivative (a small-divisor loss).
2. `SmoothFourierData.coefficient_seminorm_bound` converts the coefficient seminorm of order (l) into input torus derivatives of order (l+4), using the summable lattice majorant (sum_k(mathrm{weight}(k)^4)^{-1}). Substituting (l=m+1) gives (m+5).

Thus the Lean (m+5) is not a stray arithmetic typo: it is the explicit composition of a one-derivative inverse-multiplier loss and a four-derivative coefficient-to-supremum estimate. To establish the manuscript's (m+4), one would need a genuinely sharper step—e.g. a stronger multiplier bound on the relevant frequency set, or a sharper coefficient summability estimate that saves one derivative—and then re-prove the dependent finite-jet results. The present Lean source does not establish that sharper result.

This still does not settle whether the (m+5) estimate is used in the selected C/D endpoint witness. The next mathematical task is therefore twofold: (i) compare the exact assumptions and norms in manuscript Lemma 8.6 against the two Lean lemmas above, and (ii) either prove the missing one-derivative improvement or explicitly record that the formal development uses a stronger regularity hypothesis than the manuscript statement. Do not silently identify the two bounds.


## Exact Lemma 8.6 comparison and selected-construction use trace

The pinned upstream source was re-read at revision `f9e8bc5b38b6e212696e8a30e3e91517af887bbd`, and the manuscript PDF was parsed at the exact Lemma 8.6 location.

### Exact paper statement

Manuscript Lemma 8.6, equation (8.19), states that for the fast torus derivative
`N = v_t · ∂_y`, and a smooth zero-Haar-mean function (F) on (mathbb T^2), the unique smooth zero-mean solution satisfies
[
\|N^{-1}F\|_{C_y^m} \le C_m\|F\|_{C_y^{m+4}}, \qquad m\ge 0.
]
The proof uses the small-divisor estimate
[
|v_t\cdot k|^{-1}\le C(1+\|k\|)
]
and says that four additional torus derivatives leave a summable ((1+\|k\|)^{-3}) Fourier majorant in two dimensions. The statement is a four-derivative loss.

### Exact Lean statements and hypotheses

At the same pinned revision:

- `TorusInverse.inverse_derivativeWord_bound` bounds an output derivative word of length (m) by `coeffSeminorm (m + 1)`. Its extra derivative is the explicit multiplier loss in `norm_multiplier_le`.
- `SmoothFourierData.coefficient_seminorm_bound` requires input coordinate derivatives of order `p + 4`, with separate pure-coordinate bounds for the function and its coordinate-swapped version, and controls the weighted absolute Fourier coefficient seminorm using `summable_weight_inv_four`.
- `SmoothFamilyTorusInverse.norm_derivativeWord_inverse_le` substitutes `p = w.length + 1`; its two input derivative hypotheses are therefore `w.length + 5`.
- `SmoothFamilyTorusInverse.mixedJet_inverse_bound` has the same `w.length + 5` input order.
- `SmoothFamilyTorusInverse.inverse_finiteJets` states the uniform full-jet result as `JetBound (n + 5) ... → JetBound n ...`.

The Lean theorem hypotheses also retain parameter-jet and periodicity structure, whereas the manuscript statement is written as a (C_y^m) estimate for a smooth zero-mean torus function. The derivative-count comparison is exact at the displayed torus-variable level, but a complete formal equivalence of every norm and parameter quantifier is not asserted here.

### The extra derivative is a proof-choice gap, not an arithmetic typo

The composition is exactly
[
m \xrightarrow{\text{inverse multiplier}} m+1
\xrightarrow{\text{coefficient majorant}} m+5.
]
The manuscript proof instead uses the summable two-dimensional majorant with decay exponent three after the multiplier loss. The Lean coefficient lemma uses exponent four because it invokes `summable_weight_inv_four`. A plausible route to recover the manuscript count is to formalize summability of the weight inverse cube on the two-dimensional lattice and replace the four-power coefficient majorant by a three-power one. That would require reworking the corresponding rapid-coefficient and seminorm lemmas and rebuilding all dependent inverse-jet results. This is a proof target, not a result established by the current source.

### Actual temporal-mean route into the selected construction

The exact theorem-use path is now traced farther than imports:

1. `VariableGaugeMean.meanClass_temporalInverse_moving` obtains the uniform inverse estimate from `UniformFourierAlias.realInverse_finiteJets` and explicitly takes `hclass.bounds (m + 5)`.
2. `meanClass_desiredIncrement_moving` uses that result; `meanClass_temporalAtIndex_moving` transports it to the selected temporal index.
3. `meanClass_temporalStreamPotential` uses `meanClass_temporalAtIndex_moving`.
4. `ActualMeanPhysicalData.initialTemporal_class` and `cycleTemporal_class` invoke `meanClass_temporalStreamPotential`.
5. `cycleTemporal_nativeJets` converts the cycle temporal class into physical native-jet bounds.
6. `ActualPhysicalStageBounds.actualCycleTemporalInput` consumes those bounds; `ActualStageEstimates.temporalInput` uses that adapter in the finite-stage estimates.
7. On the initial side, `ActualCandidateAssembly.initialPotential_eq_increment` explicitly uses `ActualPhysicalStageBounds.actualInitialTemporalInput`, and the initial potential is part of the actual candidate's initialized field.

Thus the five-derivative theorem is used on the actual initial/cycle temporal-mean quantitative route, not only in an imported auxiliary module. The route supports the physical stage estimates feeding the candidate assembly. This establishes endpoint-relevant use of the inverse regularity estimate, though it does not by itself certify the complete C or D endpoint theorem.

### Endpoint-impact classification

The five-derivative loss does **not currently demonstrate an endpoint obstruction**. The relevant `MeanClass` assumptions supply derivative bounds at every finite order with the same decay exponent. The moving inverse theorem asks for the source bound at order (m+5) and returns the output bound at order (m) with that same exponent; it does not lower the exponent. The subsequent temporal-index and stream-potential estimates preserve that exponent as well.

Therefore the accurate status is:

- **Paper-to-Lean statement correspondence:** mismatch confirmed ((m+4) in the manuscript; (m+5) in Lean).
- **Downstream use:** confirmed on the actual initial and cycle temporal-mean estimate route.
- **Decay-rate impact:** no loss demonstrated; the fixed extra derivative is absorbed by the all-orders source class.
- **Endpoint impact:** not shown fatal, but the endpoint remains uncertified for the independent T2/formal-to-target reasons already recorded.
- **Required action:** either prove and use the sharper (m+4) Lean lemma, or document that the formal development uses a non-sharp (m+5) intermediate estimate and explicitly verify that all endpoint hypotheses provide the required five extra source derivatives. Do not identify the two statements as identical.
