# C endpoint: selected-candidate construction trace (partial)

Frozen upstream source: `openai/NavierStokesAndEuler@f9e8bc5b38b6e212696e8a30e3e91517af887bbd`.

This trace follows the candidate-producing branch beneath
`NavierStokesR3.ActualCandidate.selected_candidate_one_with_initial_rest`.
It is a source-level reconstruction, not yet a machine-checked T2 certificate.

## Exact construction spine

| Dependent | Prerequisite | Exact use | Classification |
|---|---|---|---|
| `NavierStokesR3.ActualCandidate.selected_candidate_one_with_initial_rest` | `NavierStokes.ActualCandidateAssembly.selected_witness` | Destructures the selected witness to obtain the schedule, extension data, forcing, and candidate properties. | Exact theorem application |
| `NavierStokes.ActualCandidateAssembly.selected_witness` | `NavierStokes.ActualCandidateAssembly.witness` | Defined by applying `witness selectedBudget selectedThreshold selectedThreshold_geometry`. | Exact theorem application |
| `NavierStokes.ActualCandidateAssembly.witness` | `NavierStokes.GermCandidateAssembly.exists_candidate_witness_of_finite_stages` | Supplies the actual initial potential, positive potential stages, direct angular data, initial/positive pressure, stage estimates, support, endpoint-extension, and axis-germ witnesses. | Exact theorem application |
| `NavierStokes.GermCandidateAssembly.exists_candidate_witness_of_finite_stages` | `StageEstimates.exists_schedule` | Extracts one schedule satisfying lower bounds, monotonicity, gap/slack, and stage-estimate conditions. | Exact theorem application |
| `NavierStokes.GermCandidateAssembly.exists_candidate_witness_of_finite_stages` | `MixedDiagonalExtensions.diagonal_awayExtensions_local` | Constructs the potential, direct, and pressure away-extension witnesses from schedule and support data. | Exact theorem application (three uses) |
| `NavierStokes.GermCandidateAssembly.exists_candidate_witness_of_finite_stages` | `LocalAngularDiagonal.spatialCut_angularSum_divergence` | Establishes the divergence property for the angular sum. | Exact theorem application |
| `NavierStokes.GermCandidateAssembly.exists_candidate_witness_of_finite_stages` | `origin_blowup` | Establishes the blow-up behavior of the mixed velocity sum. | Exact theorem application |
| `NavierStokes.GermCandidateAssembly.exists_candidate_witness_of_finite_stages` | `CandidateConsequences.mixed_exists_force_with_consequences` | Produces the forcing and packages candidate properties plus consequences. | Exact theorem application |

## What the finite-stage theorem actually consumes

The call from `ActualCandidateAssembly.witness` supplies, rather than assumes away, the following data:

- `ActualCandidateConstruction.qbig_pos`;
- the initial physical potential and pressure;
- positive potential and pressure stages;
- direct angular data;
- the combined `StageEstimates` witness;
- shrinking-support properties for initial fields and all positive stages;
- one-sided endpoint-extension witnesses for potential, direct, and pressure stages;
- axis-zero germ conditions for the initial and potential stages.

The selected parameters are fixed in `ActualCandidateConstruction`:
`selectedBudget = 0`, and `selectedThreshold` is the starting threshold at budget zero, with a proof that it exceeds the geometric threshold. Thus the final selected candidate is obtained by instantiating the general finite-stage construction with a concrete selected parameter pair.

## Important limitation

This is not the complete transitive proof closure. In particular, the supplied `StageEstimates`, endpoint-extension, support, and axis-germ proofs expand into substantial analytic subdevelopments. Their exact theorem-use dependencies, instances, and generated dependencies still need enumeration. A source-level table of the eight principal applications is not a complete T2 graph.

The construction trace does establish a useful architectural fact: the endpoint candidate is not introduced as an unexplained existential assumption at the top-level theorem. The selected candidate is assembled from finite-stage estimates, support/extension data, a selected schedule, and a force-construction theorem. Whether every analytic premise is itself fully discharged and correctly corresponds to the intended manuscript remains a separate audit.

## Whole-space uniqueness branch

The same pinned source shows that
`WholeSpaceUniqueness.classical_uniqueness_on_Icc` constructs
`PressureRecovery.Hypotheses` directly from the supplied smoothness,
divergence, residual-equality, and finite-energy assumptions. It then:

1. derives a uniform (L^2) bound for (u-v);
2. derives a uniform (L^3) bound for the compactly supported reference velocity;
3. derives a uniform (L^1) bound for the tensor difference;
4. calls `PressureFlux.exists_uniform_actual_pressure_flux_bound`;
5. obtains the reference gradient bound and a radius beyond which the cutoff-weight derivative vanishes; and
6. passes the pressure envelope to `WholeSpaceComparisonClosure.eq_of_pressure_flux_bound`.

The comparison theorem `compact_candidate_excludes_global_solution` supplies these hypotheses from the compact candidate and a hypothetical global comparator solution, then invokes `classical_uniqueness_on_Icc`. This confirms the pressure-flux estimate is consumed by the actual C contradiction path.

## T2 classification

- The listed theorem applications are source-observed.
- The finite-stage and uniqueness branches are not transitively closed in this document.
- Imports alone are not counted as dependency edges.
- No converse dependency-completeness check has been performed.
- No Lean-checked rank certificate or endpoint formal-to-target correspondence is supplied here.

**Verdict: partial source audit only; C remains uncertified by GATTS-CMI.**
