# C endpoint: T2 dependency trace (partial, source-pinned)

## Status

- Upstream source: `openai/NavierStokesAndEuler`
- Pinned revision: `f9e8bc5b38b6e212696e8a30e3e91517af887bbd`
- Target declaration: `NavierStokes.Comparator.navier_stokes_breakdown_R3`
- Classification: **source-observed exact applications; not yet a machine-checked T2 certificate**
- Graph completeness: **partial**. The endpoint adapter and principal whole-space proof spine are traced. The transitive construction and all helper dependencies have not yet been exhaustively enumerated.
- No claim is made here that C is independently re-proved or certified by GATTS-CMI.

## Exact application spine

The following edges are supported by theorem-body applications at the pinned revision. Edge orientation is `dependent -> prerequisite`.

| Dependent declaration | Prerequisite declaration | Exact use / evidence | Classification |
|---|---|---|---|
| `NavierStokes.Comparator.navier_stokes_breakdown_R3` | `NavierStokes.ComparatorBridge.navier_stokes_breakdown_R3` | `exact ComparatorBridge.navier_stokes_breakdown_R3 nu hnu` in `NavierStokes/ComparatorSolution.lean` | exact application |
| `NavierStokes.ComparatorBridge.navier_stokes_breakdown_R3` | `NavierStokesR3.theorem_1_1` | `obtain ⟨u, p, f, K, h, hglobal⟩ := NavierStokesR3.theorem_1_1 ν hν` in `NavierStokes/ComparatorR3Theorem.lean` | exact application |
| `NavierStokes.ComparatorBridge.navier_stokes_breakdown_R3` | `NavierStokesR3.comparator_of_breakdown` | `exact NavierStokesR3.comparator_of_breakdown h hglobal` in the same theorem body | exact application |
| `NavierStokesR3.theorem_1_1` | `NavierStokesR3.theorem_1_1_with_initial_rest` | `obtain ... := theorem_1_1_with_initial_rest ν hν` | exact application |
| `NavierStokesR3.theorem_1_1_with_initial_rest` | `NavierStokesR3.ActualCandidate.selected_candidate_one_with_initial_rest` | obtains the viscosity-one candidate and initial-rest witness, then rescales it | exact application |
| `NavierStokesR3.theorem_1_1_with_initial_rest` | `NavierStokesR3.ProblemStatement.CandidateProperties.no_global_solution_one` | `hc.no_global_solution_one ⟨normalized_global_solution hν v⟩` discharges the no-global-solution conjunct | exact application |
| `NavierStokesR3.ProblemStatement.CandidateProperties.no_global_solution_one` | `NavierStokesR3.WholeSpaceUniqueness.candidate_global_agrees_before_one` | its proof applies `h.not_global_agreement` to the global competitor and this agreement theorem | exact application |
| `NavierStokesR3.WholeSpaceUniqueness.candidate_global_agrees_before_one` | `NavierStokesR3.WholeSpaceUniqueness.candidate_unique_on_Icc` | exact call in the global-agreement proof | exact application |
| `NavierStokesR3.WholeSpaceUniqueness.candidate_unique_on_Icc` | `NavierStokesR3.WholeSpaceUniqueness.classical_uniqueness_on_Icc` | exact call in the positive-time branch; the zero-time branch is handled directly | exact application |
| `NavierStokesR3.WholeSpaceUniqueness.classical_uniqueness_on_Icc` | `NavierStokesR3.PressureFlux.exists_uniform_actual_pressure_flux_bound` | constructs the pressure-flux bound from the comparison hypotheses and uniform norm bounds, then passes it to the closure | exact application |
| `NavierStokesR3.WholeSpaceUniqueness.classical_uniqueness_on_Icc` | `NavierStokesR3.WholeSpaceComparisonClosure.eq_of_pressure_flux_bound` | final closure call consumes the bound produced above | exact application |
| `NavierStokesR3.comparator_of_breakdown` | `NavierStokesR3.globalSolutionOfComparator` | a hypothetical comparator solution is converted into a `GlobalFiniteEnergySolution`, contradicting `hglobal` | exact application |
| `NavierStokesR3.comparator_of_breakdown` | `NavierStokesR3.forceConditionDecay_of_compact` | the compact force and smoothness hypotheses establish comparator force decay | exact application |

## Important distinction: two C adapters

The source contains both:

1. `NavierStokesR3.comparator_of_breakdown`, which translates the paper's `CandidateProperties` and its no-global-solution theorem into the comparator statement; and
2. `NavierStokes.ComparatorBridge.option_C_of_compact_candidate`, which directly constructs comparator data from `R3CompactCandidate.Properties` and calls `compact_candidate_excludes_global_solution`.

The actual declaration `NavierStokes.ComparatorBridge.navier_stokes_breakdown_R3` uses the first route via `NavierStokesR3.theorem_1_1`. The second adapter is not on that declaration's direct proof path and must not be recorded as a dependency edge of the selected C endpoint merely because it is in the same file/module.

## Dependency classes still to enumerate

The current graph is not complete. The following are deliberately not promoted to certified T2 edges yet:

- The full proof dependency closure of `ActualCandidate.selected_candidate_one_with_initial_rest`, including `ActualCandidateAssembly.selected_witness`, its construction modules, and the analytic estimates used to build the candidate.
- Every helper theorem and instance used by `CandidateProperties.no_global_solution_one`, the whole-space uniqueness chain, pressure recovery, localized estimates, commutators, and the final comparison closure.
- Implicit typeclass/instance dependencies, notation/elaboration-generated dependencies, and any proof irrelevance or classical-choice dependencies.
- The exact correspondence from the formal comparator proposition to the intended external CMI statement. The declaration is a Lean proposition with its own comparator definitions; source identity alone does not establish external semantic equivalence.
- The full axiom audit and trust boundary for the endpoint declaration.

## T2 acceptance conditions

A complete certificate must provide, for each dependent declaration:

1. a stable declaration identity (repository, commit, module, declaration name);
2. the exact prerequisite list;
3. a witness for each prerequisite edge tied to an elaborated theorem application or an explicitly justified implicit/generated dependency;
4. the converse completeness check: no actual dependency omitted from the prerequisite list;
5. a source digest and locator for both declaration and edge witness;
6. a machine-checked rank decrease for every edge in the finite accepted graph; and
7. a separate formal-to-target correspondence witness.

The present document satisfies only a source-level subset of items 1–3. It does **not** satisfy the converse completeness check, machine-checked rank condition, or formal-to-target correspondence. The graph must therefore remain provisional and cannot be used to instantiate the C endpoint certificate.

## Source files inspected

All source files below were read from the same pinned upstream commit:

- `NavierStokes/ComparatorSolution.lean`
- `NavierStokes/ComparatorR3Theorem.lean`
- `NavierStokes/R3/ComparatorBridge.lean`
- `NavierStokes/R3/Theorem.lean`
- `NavierStokes/R3/CandidateBreakdown.lean`
- `NavierStokes/R3/ActualCandidate.lean`
- `NavierStokes/R3ActualCandidate.lean`
- `NavierStokes/R3/ProblemStatement.lean`
- `NavierStokes/R3/WholeSpaceUniqueness.lean`
- `NavierStokes/R3FiniteEnergyComparison.lean`



## Lean finite source-edge ledger (new)

A first machine-checked ledger has been added at
`GATTS/CMICSourceTrace.lean` and imported by `Main.lean`.

It records 21 source-audited edges across the endpoint adapter, C theorem
bridge, selected-candidate construction, finite-stage witness, whole-space
uniqueness, pressure-flux closure, and comparator translation.

The Lean module proves three limited properties of this finite ledger:

1. every recorded edge strictly decreases the supplied natural-number rank;
2. every edge record has a nonempty source-file locator and application note;
3. the graph is exactly the projection of the edge-record list.

The ledger also declares a 12-item open frontier covering the remaining
initial-invariant fields, particular-cycle data, native residual and source
bounds, modulated weighted-phase estimates, chart transport, stage smoothness,
pressure/comparison helpers, implicit/generated dependencies, trust audit,
and formal-to-target correspondence.

**Important scope limitation:** these are checks on a manually transcribed,
source-audited finite ledger. The source-file and application strings are not
Lean proof terms, do not authenticate the upstream theorem elaboration, and
do not establish that the edge list is complete. In particular, the
projection theorem proves consistency between the ledger and its graph, not
converse completeness against the actual compiled dependency graph.

Therefore `cSourceTraceCertified` is deliberately `false`. This is a
machine-checked partial T2 ledger, not an endpoint certificate. The next
required step is to replace textual edge evidence with extracted/elaborated
dependency evidence and close the declared frontier before any C endpoint
certificate can be instantiated.


## Further finite source-ledger expansion

The Lean source ledger has since been expanded beyond the original 21-edge
endpoint spine. It now also contains:

- an exact 36-field enumeration for the initialized analytic invariant,
  distinguishing the strengthened `inputSupport` record update;
- an exact 12-field enumeration for `ActualParticularCycleData.Data`;
- typed rank-checked subgraphs for amplitude/pressure bounds, native residual
  and source-class transport, native corrected/pressure/Gaussian regularity,
  and the run-invariant induction/preservation split;
- an exact 20-field enumeration for `CorrectionAnalyticStep.StepData`;
- an exact 8-field enumeration for `CorrectionAnalyticStep.StepResult`.

The new enumerations prove no duplicates and exact projection from their
source maps; the typed edge subgraphs prove rank decrease and nonempty
locators. These are checked source-audit bookkeeping properties. They do not
prove transitive completeness of the PDE estimate graph or authenticate
remote source strings as theorem evidence.

The CMI endpoint remains uncertified. The main remaining mathematical T2
work is the internal proof of `CorrectionAnalyticStep.step`, the helper
lemmas feeding its StepData, and complete transitive closure of the candidate
construction and uniqueness/pressure-comparison branches. T4
formal-to-target correspondence remains separate.
