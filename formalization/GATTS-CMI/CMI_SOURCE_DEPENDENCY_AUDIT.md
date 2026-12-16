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
