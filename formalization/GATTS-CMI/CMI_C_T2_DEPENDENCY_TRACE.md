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


## Internal analytic-step proof spine (source audit expansion)

Pinned upstream revision:
`openai/NavierStokesAndEuler@f9e8bc5b38b6e212696e8a30e3e91517af887bbd`.

The actual constructor route is
`ActualParticularCycleData.actual_data` →
`ActualCyclePreservation.particularData` →
`waveData_of_particular` →
`stepData_of_waves` →
`stepData_of_particular` →
`stepResult_of_particular` →
`CorrectionAnalyticStep.step` →
analytic field of `next_runInvariant_of_particular`.

The actual `StepData` contains 20 fields. The production factory constructs
them from the incoming invariant and actual particular-cycle data; it does
not ask the caller to assume the next invariant or the step estimates.
The most important concrete sources are
`ActualCycleAssembly.assembly`, `assembly_supports`,
`core_normal`, `core_frequency`, `core_angular`,
`family_primary_smooth`, `family_primary_periodic`,
`rank_geometry`, and
`ActualSignedMeanBinding.family_requested_cross_tail`.

The body of `CorrectionAnalyticStep.step` explicitly performs these
operations:

1. `assembledCovarianceIncrement_mem` establishes the particular
   covariance increment bound.
2. `SignedMeanGain.signed_tensor_bounds`, together with the exact
   after-particular representation and signed tangent/curl identity,
   establishes the signed covariance increment bound.
3. `WaveData.covariance_moving` and
   `symmetricCovariance_moving` establish moving-field controls for the
   covariance and cross tensors.
4. `waveStage_mean_gain` derives the first intermediate mean/primitive
   estimates from the incoming primitive, cumulative and debt data.
5. `SignedCrossDefectClass.residual_defects_all_exponents_of_primitive`
   derives the finite-head cross defects using the supplied fixed-tail
   identity.
6. A second wave-stage primitive, temporal-stage reconstruction and
   `rankGeometry_for_state` provide the temporal/rank inputs.
7. `CrossBasedMeanComposition.CycleParameters.mean_gain_from_waves_of_cross_defects`
   combines the covariance, cross-defect, temporal/rank, mass and debt
   inputs. Its output is unpacked into temporal, rank, pressure, cumulative,
   debt, theta and axial estimates.
8. `ActualCycleExcluded.nextAxisymmetricAlias_all_powers` derives the
   alias estimate; `assemble` constructs the next invariant; and
   `finalBlock_increment_bounds` supplies the coefficient increment
   estimates.

The eight returned `StepResult` fields are the next analytic invariant,
temporal increment, rank increment, pressure increment, velocity
coefficient increment, pressure coefficient increment, after-signed theta
residual, and after-signed axial residual.

**T2 status update:** the major internal proof spine is now source-observed
at theorem-application level, and the actual data-to-step factory route is
identified. This is more precise than the prior StepData/StepResult
constructor inventory. It is still not a proof-carrying edge graph:
the transitive premises of the listed estimate/assembly theorems have not
been closed, and no comparison against Lean's elaborated dependency graph
has established edge-list completeness. No CMI endpoint certification is
claimed.


## Second-level expansion of the analytic-step dependencies

Pinned upstream:
`openai/NavierStokesAndEuler@f9e8bc5b38b6e212696e8a30e3e91517af887bbd`.

The previous section identified the direct calls inside
`CorrectionAnalyticStep.step`. This pass expanded their immediate
proof mechanisms:

| Step dependency | Immediate proof mechanism | Actual evidence required |
|---|---|---|
| `assembledCovarianceIncrement_mem` | Exact finite-label representation, then `LabelSumBounds.harmonic_covariance_increment_sum_mem` | Injective labels, positive levels, windows/slot geometry, band limits, same carriers, uniform coefficients, zero modes, masks, support |
| `signed_tensor_bounds` | `incrementTensor_mem` plus `remainderTensor_mem` | Signed-family band/carrier/coefficient/support conditions |
| `waveStage_mean_gain` | `gaugeWaveStage_mean_from_covariance` | Primitive regularity, operator/base/cumulative bounds, moving covariance, covariance class, fixed reconstructed pressure |
| `residual_defects_all_exponents_of_primitive` | Primitive-data regularity plus finite-head mean-class promotion | Moving residual regularity and exact requested-cross agreement after tail start |
| `mean_gain_from_waves_of_cross_defects` | `fourStage_mean_gain_of_cross_defects` | First wave-stage gain, signed mean/debt gain, temporal/rank mean-stage construction |
| `nextAxisymmetricAlias_all_powers` | Derive primitive data after signed/rank stages, then combine temporal and pressure aliases | Moving covariance, rank geometry, cumulative bounds, covariance classes, alias baseline |
| `finalBlock_increment_bounds` | Add particular and signed coefficient classes; normalize identities | Actual particular/signed velocity and pressure block classes |

Additional source observations:

- `assembledCovarianceIncrement_mem` is in `CorrectionStep.lean` and
  delegates to `LabelSumBounds.harmonic_covariance_increment_sum_mem`.
  The actual caller supplies the finite-label representation and support
  conditions from the constructed cycle.
- `signed_tensor_bounds` in `SignedMeanGain.lean` is a two-part
  increment/remainder estimate. The physical signed covariance identity is
  separately supplied by the before-signed representation and tangent/curl
  decomposition.
- `waveStage_mean_gain` in `CorrectionStep.lean` is a wrapper around
  `gaugeWaveStage_mean_from_covariance`; pressure reconstruction, residual
  covariance-change identities, cumulative bounds, and debt update are
  separate proof components.
- `residual_defects_all_exponents_of_primitive` converts primitive data
  to the gauge interval, derives moving residual regularity, and invokes
  finite-head promotion using the exact cross-tail equality.
- `fourStage_mean_gain_of_cross_defects` first constructs a particular
  wave stage, then the signed stage, then temporal/rank stages. The pressure
  increment is combined by an explicit additive decomposition.
- `nextAxisymmetricAlias_all_powers` derives after-signed and after-rank
  primitive data before estimating the refreshed alias. Its cumulative
  and covariance hypotheses are supplied by the analytic-step result and
  the two covariance increments.
- `finalBlock_increment_bounds` is a linear coefficient-class argument,
  not the source of the particular/signed coefficient estimates.

### Revised T2 frontier

The analytic-step proof can now be represented as a multi-level DAG rather
than eight opaque theorem-name nodes. The next lower-level expansion should
prioritize:
1. `LabelSumBounds.harmonic_covariance_increment_sum_mem` and the
   concrete `ActualPrimaryCovariance`/assembly hypotheses;
2. `incrementTensor_mem` and `remainderTensor_mem`;
3. `gaugeWaveStage_mean_from_covariance` and its
   `GaugeDebtIncrement` reconstruction dependencies;
4. `bandSignedStage_mean_debt_of_cross_defects`;
5. `meanStages_constructed` and rank-state estimates;
6. the concrete alias estimates in `GaugeExcludedBounds`.

This is still a source-observed dependency expansion. The edge list is
not yet authenticated against Lean's elaborated dependencies, and several
lower-level theorem closures remain unexpanded. Therefore it is not a
complete T2 certificate and does not justify instantiating the C endpoint.


## Second-level theorem expansion: covariance, wave-stage and alias branches

Pinned upstream:
`openai/NavierStokesAndEuler@f9e8bc5b38b6e212696e8a30e3e91517af887bbd`.

### Particular covariance increment

`CorrectionStep.assembledCovarianceIncrement_mem` is not an unexplained estimate. Its proof:

1. rewrites the actual state oscillation using the supplied field-sum representation;
2. converts each mode's uniform velocity bounds into uniform coefficient bounds using the zero-mode hypotheses;
3. invokes `LabelSumBounds.harmonic_covariance_increment_sum_mem`;
4. uses injective labels, positive label levels, nonnegative bounded weights, nonzero angular frequencies, and supported-oscillation hypotheses.

This identifies a concrete next T2 branch: expand
`harmonic_covariance_increment_sum_mem` and its modewise harmonic interaction lemmas. The covariance theorem is conditional on explicit modewise data; the remaining issue is tracing the production of those data from particular-cycle invariants.

### Signed covariance increment

`CorrectionStep.assembledSigned_stateTensor_mem` reduces the signed tensor remainder to
`SignedFamily.remainder_sum_mem`. Its hypotheses split into four supported families (primary, old, tangent, curl), label injectivity/levels, and exponent inequalities. The state update is rewritten using `covariance_actual_update`; the algebraic remainder is then bounded by the signed-family sum theorem.

This gives a finite intermediate graph:
`SignedFamily` bounds + supported families + exact update representation
→ signed remainder sum bound → assembled signed tensor bound.
The source-level trace still needs to expand `remainder_sum_mem` and the constructors of the four family bounds.

### Wave-stage mean gain

`CorrectionStep.waveStage_mean_gain` delegates the pressure, cumulative, theta, axial, and debt estimates to
`gaugeWaveStage_mean_from_covariance`. That theorem constructs regularity of the updated mean and covariance through
`GaugeDebtIncrement.waveStage_mean_regular` and
`waveStage_covariance_regular`, establishes the pressure increment via
`reconstructState_pressure_change_class`, and obtains theta/axial changes from covariance-change identities plus operator bounds. The cumulative update is supplied by
`gaugeWaveStage_cumulative`. It then derives the full-request estimate from the new primitive invariant using
`fullRequest_bounds_of_primitive`.

The actual `waveStage_mean_gain` wrapper converts the incoming primitive invariant and moving-field covariance hypotheses into the regularity inputs, invokes the gauge-level theorem, and obtains the next primitive invariant through `H.waveStage`. Thus the wave-stage estimate has an explicit regularity → pressure/cumulative/debt → primitive → full-request dependency chain.

### Temporal and rank reconstruction

`MeanStageRegularity.temporalStage_primitive` calls
`temporalIncrement_moving` and preserves covariance by the exact
`GaugeDebtIncrement.temporalStage_covariance` identity.

`rankGeometry_for_state` reuses the fixed geometric fields but reconstructs the state-dependent debt smoothness from the incoming primitive invariant. In particular, `debt_smooth` derives its three debt components from radial moments of the source, angular-flux and axial-flux regularity. This is a useful example of a state-dependent invariant being rebuilt rather than assumed.

### Alias estimate

`ActualCycleExcluded.nextAxisymmetricAlias_all_powers` first constructs both stage primitives with `stage_primitives`, then obtains:

- temporal alias bounds from `GaugeExcludedBounds.temporalAliasState_mean_bounds`;
- new pressure-alias bounds from `GaugeExcludedBounds.pressureAliasState_mean_bounds` applied to the after-rank state;
- old pressure-alias bounds from the same theorem applied to the incoming state.

The final alias is the sum of the temporal alias, new pressure alias, and negative old pressure alias. The theorem explicitly consumes both moving covariance increments, covariance bounds, cumulative bounds, rank geometry, and the after-signed axial residual.

### Updated T2 boundary

The source-level proof spine now has theorem-application evidence for the covariance, signed covariance, wave-stage, temporal/rank and alias branches. The principal unresolved expansion points are:

- `LabelSumBounds.harmonic_covariance_increment_sum_mem`;
- `SignedFamily.remainder_sum_mem`;
- `GaugeDebtIncrement.waveStage_mean_regular` and `waveStage_covariance_regular`;
- `reconstructState_pressure_change_class` and `gaugeWaveStage_cumulative`;
- `temporalIncrement_moving` and the rank-debt radial-moment lemmas;
- `GaugeExcludedBounds.temporalAliasState_mean_bounds` and `pressureAliasState_mean_bounds`;
- constructors of the modewise and moving-field hypotheses from the actual particular-cycle invariant.

These are named mathematical dependencies observed in the pinned source, not yet Lean-generated complete dependency edges. No T2 completeness or endpoint certification is claimed.


## Covariance assembly, final-block closure, and alias refresh

Pinned source: `openai/NavierStokesAndEuler@f9e8bc5b38b6e212696e8a30e3e91517af887bbd`.

### Particular covariance
`CorrectionStep.assembledCovarianceIncrement_mem` has an explicit
finite-sum structure. It requires injective slot labels, positive label
levels, continuous windows, band-limited blocks, same-carrier matching,
uniform velocity bounds, zero-mode exclusions, nonnegative and bounded
partition weights, nonzero angular frequency, supported oscillations,
and an exact finite-sum representation of the current oscillation.
It derives coefficient bounds via
`LabelSumBounds.uniform_coefficients_of_nonzero` and delegates the
tensor estimate to
`LabelSumBounds.harmonic_covariance_increment_sum_mem`.

**Next T2 target:** expand the harmonic covariance sum theorem and its
coefficient/support prerequisites into theorem-backed edges. The current
audit identifies the complete immediate premise list, not the transitive
closure beneath those lemmas.

### Final-block increment
`CorrectionStep.finalBlock_increment_bounds` assumes four uniform
harmonic estimates for the particular/signed velocity/pressure blocks.
It combines the particular and signed estimates at the target exponents
and closes by ring algebra using the final-block reconstruction identity.
The theorem itself adds no new analytic estimate. Its inputs are the
actual proof obligations. The next residual estimate,
`meanStages_residual_gain`, additionally consumes temporal and rank
increment bounds, final-block velocity interaction, normal/frequency/
angular bounds, off-core vanishing, and an old residual bound.

### Axisymmetric alias refresh
`ActualCycleExcluded.nextAxisymmetricAlias_all_powers` consumes
incoming primitive data; moving-field witnesses for both covariance
increments; rank geometry; operator/base/cumulative bounds; covariance
bounds; after-signed axial-residual control; and all-exponent bounds for
the old alias.

Its internal chain is:
1. `PrimitiveData.waveStage` for the particular update.
2. A second `PrimitiveData.waveStage` for the signed update.
3. `MeanStageRegularity.temporalStage_primitive`.
4. `MeanStageRegularity.rankGeometry_for_state`.
5. `MeanStageRegularity.rankStage_primitive`.
6. `GaugeExcludedBounds.temporalAliasState_mean_bounds` for the
   after-signed state.
7. `GaugeExcludedBounds.pressureAliasState_mean_bounds` for the
   after-rank and incoming states.
8. Algebraic assembly of the refreshed alias.

The helper `stage_primitives` separately confirms the two wave-stage
transitions and temporal/rank primitive construction. The helper
`afterRank_covariance_mem` shows covariance is changed only by the two
wave increments; temporal and rank stages preserve it. This is a useful
state-transition invariant for the GATTS graph.

**Status:** these are source-observed theorem-application dependencies.
The transitive premises inside the named helper theorems and comparison
with Lean's elaborated dependency graph remain outstanding. This is not
yet T2 certification or endpoint certification.


## Third-level expansion: harmonic covariance and alias regularity

Pinned upstream source:
`openai/NavierStokesAndEuler@f9e8bc5b38b6e212696e8a30e3e91517af887bbd`.

### Harmonic covariance sum: exact proof decomposition

The theorem `LabelSumBounds.harmonic_covariance_increment_sum_mem` reduces the assembled covariance increment to three source-level steps:

1. `harmonic_covariance_sum_mem` bounds the mixed covariance of the two finite active-label sums.
2. The same theorem, with the second family paired with itself, bounds the signed-family quadratic term.
3. `covariance_increment_exact` identifies the exact increment as the two mixed terms plus the quadratic term; exponent monotonicity combines their classes.

The mixed-sum theorem itself factors as:

- `uniform_mixedBlockCovariance`: derive a uniform single-label covariance class from the two families' velocity coefficient bounds;
- `supported_covariance_sum_mem`: transfer single-label estimates to the finite sum using label-window support and disjoint native slots;
- `supported_covariance_fieldSum_eq`: identify the covariance of the assembled fields with the sum of same-label covariances.

The single-label estimate factors further:

- `uniform_realAngularProduct` converts band-limited complex velocity coefficients into real Fourier coefficients and invokes `uniform_angularProduct`;
- `uniform_angularProduct` uses finite Fourier support and a uniform wave-bilinear mean estimate to bound the angular product;
- `HarmonicCovariance.realAngularProduct_eq` identifies that Fourier calculation with the actual angular average of the harmonic fields.

The support transfer is not a generic orthogonality assertion: `supported_cross_product_zero` uses disjoint closed windows and disjoint lifted native-slot supports to kill cross-label products. `window_sum_memClass` then sums the surviving same-label terms with the explicit finite-sum jet factor 2250. The source proof therefore depends on actual support separation, label injectivity/level conditions, and the coefficient/Fourier estimates—not merely on finite cardinality.

### Temporal alias: source-to-decay chain

`GaugeExcludedBounds.temporalAliasState_mean_bounds` obtains reconstructed axial-residual regularity from `PrimitiveData.axial_reconstructed`, then calls `GaugeAliasDecay.temporalAliasState_axial_mem`. That theorem:

1. applies `temporalAxialDifference_mem` to the smooth, supported, periodic raw axial residual;
2. applies `meanClass_fastAtIndex` using the index-gap bound;
3. negates the resulting derivative estimate and rewrites the actual temporal gauge/operator formula.

The temporal alias is thus derived from the raw axial residual class plus the primitive invariant, fixed-pressure reconstruction, fast-coefficient identity, temporal direction identity, and index-comparability bounds. It is not an independent all-orders assumption.

### Pressure alias: source-to-decay chain

`GaugeExcludedBounds.pressureAliasState_mean_bounds` obtains smoothness/support/periodicity of the source through `PrimitiveData.source`, and obtains the required radial mean class through `state_gr_mem` from operator, base, cumulative, and covariance bounds. It then invokes `GaugeAliasDecay.pressureAliasState_radial_mem`.

That lemma converts the radial source to a pressure source, proves the normalized pressure source has zero measured mass from its compact radial support, and applies `meanClass_compactAlias_superflat`. The resulting pressure alias is superflat at every target exponent. The same route is used for the after-rank and incoming states; the after-rank covariance/cumulative facts are separately propagated from the two wave increments and temporal/rank state transitions.

### Temporal and rank stages

`MeanStageRegularity.temporalStage_primitive` obtains the temporal increment from `temporalIncrement_moving` and preserves covariance by the exact `GaugeDebtIncrement.temporalStage_covariance` identity.

`rankGeometry_for_state` copies the state-independent geometric fields from an existing rank-geometry witness, but reconstructs the state-dependent debt smoothness from the incoming primitive invariant. The debt proof uses radial moments of the source, angular-flux and axial-flux regularity. This is a genuine rebuild step, not a free debt-smoothness input.

### Final-block and residual closure

`finalBlock_increment_bounds` is algebraic once four uniform harmonic estimates for the particular/signed velocity/pressure blocks are supplied. It weakens the particular exponent, adds the signed estimate, and closes by the exact final-block identity.

`meanStages_residual_gain` then consumes the temporal and rank increment bounds, final-block uniform velocity interaction, normal/frequency/angular estimates, off-core vanishing, and the old residual bound. It delegates the analytic update to `meanStage_residual_uniform`; the mean identity for the two successive updates and the updated increment bounds are explicit premises to that theorem.

### Revised frontier and qualification

The source-observed expansion now reaches the internal theorem structure of the harmonic covariance estimate and the temporal/pressure alias decay estimates. The next useful audit targets are:

1. `uniform_angularProduct` → `uniform_wave_bilinear_mean` and its coefficient-jet inputs;
2. `supported_covariance_fieldSum_eq` and the exact geometric disjointness lemmas;
3. `temporalAxialDifference_mem`, `meanClass_fastAtIndex`, and `meanClass_compactAlias_superflat`;
4. `state_gr_mem` and the source/radial-moment regularity constructors;
5. constructors of the four block estimates consumed by `finalBlock_increment_bounds`, and the detailed premises of `meanStage_residual_uniform`.

These are source-observed theorem applications and proof decompositions at the pinned revision. The audit still does not compare the full transitive closure with Lean's elaborated dependency graph, and it does not establish T2 completeness or T4 endpoint correspondence. No C/D endpoint certification is claimed.


### Third-level expansion: harmonic covariance and excluded-alias regularity

Pinned upstream remains `openai/NavierStokesAndEuler@f9e8bc5b38b6e212696e8a30e3e91517af887bbd`.
This pass inspected `LabelSumBounds.lean`, `GaugeAliasDecay.lean`,
`GaugeExcludedBounds.lean`, `MeanIncrementBounds.lean`,
`VariableGaugeMean.lean`, and `HarmonicSourceSupport.lean`.

#### A. Harmonic covariance: exact analytic reduction

The single-label estimate is now expanded to the following chain:

1. `uniform_mixedBlockCovariance` applies `uniform_realAngularProduct` to the velocity components of two harmonic blocks, then identifies the resulting real angular product with the actual `bilinearCovariance`.
2. `uniform_realAngularProduct` converts complex coefficients to real Fourier coefficients, uses the finite band support `[-N,N]), and invokes `uniform_angularProduct`.
3. `uniform_angularProduct` forms the finite convolution sum
   `∑ j ∈ F, a_j * b_{-j}`. Each summand is bounded by
   `uniform_wave_bilinear_mean`; finite summation preserves the mean class.
   The Fourier product identity identifies this finite sum with the angular average.
4. `uniform_wave_bilinear_mean` uses the bilinear closure of
   `UniformClass` and the pointwise inequalities (0≤P≤1).
   Here `UniformWaveClass` is not an independent black box: it is
   `UniformClass` with weight `sqrt(ζ) * P`. Multiplying two such
   bounds produces `ζ * P²), which is dominated by `ζ) because
   (0≤P≤1). This gives the target `UniformMeanClass` at exponent
   `α+β`.
5. The real-coefficient conversion explicitly combines the (j) and
   (-j) modes with complex conjugation. The angular product identity
   requires nonzero angular frequency; no slow derivative of the phase
   or carrier frequency is paid in this covariance estimate.

This is a substantive proof reduction: the per-label covariance estimate
is finite Fourier algebra plus a bilinear weighted-mean estimate, rather
than a free covariance bound. Its remaining source frontier is the
construction of the two input `UniformWaveClass` families and the exact
finite-band/same-carrier hypotheses at the actual caller.

#### B. Cross-label cancellation is geometric

`supported_covariance_fieldSum_eq` rewrites covariance of finite field
sums as the sum of same-label covariances. Its key premise is
`supported_cross_product_zero`: for distinct labels, nonzero values of
the two oscillations force their supports into two closed windows.
The slot system's disjointness theorem, together with
`closedWindow_adjacency`, proves those windows disjoint when the labels
are distinct and satisfy the level condition. Injectivity of the label
map converts distinct labels into distinct slot labels.

Then `supported_covariance_sum_mem` applies the window-sum estimate
`window_sum_memClass` and rewrites by the exact field-sum covariance
identity. Thus the cross-term cancellation is tied to the actual
partitioned slot geometry, not merely asserted as orthogonality.

The harmonic wrapper `harmonic_covariance_sum_mem` supplies
`uniform_mixedBlockCovariance` for each label and then invokes this
support argument. This closes the previously identified middle layer
of the particular covariance estimate at the theorem-application level.
It does not yet enumerate every constructor premise for the actual
particular and signed block families.

#### C. Temporal alias: source, inverse, and index transport

The actual temporal alias route now has these explicit steps:

- `temporalSource_mem` obtains the temporal source class by applying
  `meanClass_temporalAtIndex_moving` to the moving temporal class and
  then multiplying by the radial factor.
- `temporalAxialDifference_mem` constructs the moving temporal source
  from the smooth, supported, periodic axial residual. It applies
  `meanClass_dividedAlias_superflat` using the zero-mass identity
  `temporalSource_zero_mass`, then identifies the result with the
  actual divided temporal alias.
- `temporalAliasState_axial_mem` turns that estimate into the stored
  fast-index coefficient with `meanClass_fastAtIndex`. This requires
  both lower and upper bounded-gap comparisons between the selected
  index and the native index.
- `temporalAliasState_mean_bounds` obtains smoothness/support/
  periodicity of the reconstructed axial residual from
  `PrimitiveData.axial_reconstructed`, then applies the preceding
  result and transports it to vector and angular components.

This makes the index bookkeeping and the zero-mass source condition
visible. The moving inverse/mean estimate remains an endpoint-relevant
dependency; its exact derivative-order discrepancy with manuscript
Lemma 8.6 remains as recorded in the main audit.

#### D. Pressure alias: radial source and compact localization

The pressure route is now expanded one layer further:

- `state_gr_mem` is a derived estimate, not an input hypothesis.
  It calls `radialSource_mem` using operator bounds, base bounds,
  cumulative velocity bounds, and all covariance mean-class bounds.
- `pressureAliasState_mean_bounds` obtains smoothness, support, and
  periodicity of the actual pressure source from
  `PrimitiveData.source`, derives the radial source class through
  `state_gr_mem`, and invokes `pressureAliasState_radial_mem`.
- `pressureAliasState_radial_mem` first constructs the compact pressure
  source with `meanClass_pressureSource`. That construction subtracts
  the radial density times the measured pressure mass; the mass estimate
  is obtained from `MeanMomentBounds.meanClass_pressureMass_lift),
  not assumed to vanish. It then applies
  `meanClass_compactAlias_superflat).
- `meanClass_compactAlias_superflat` obtains an inverse-frequency
  estimate from `actual_inverse_frequency_bound), converts the source
  to local band-jet bounds, and invokes
  `localBandJets_compactAlias_gain`. The latter gains arbitrary target
  exponent by spending finitely many source derivatives: for target
  exponent β it chooses p with β ≤ α + κp and requests source jets of
  order (m+6p+4). A compact-alias interior-support lemma then returns
  the result to the moving mean class.

This reveals an additional finite-derivative cost in the compact pressure
alias construction. It is not, by itself, an exponent obstruction when
the source hypothesis supplies all finite jet orders at the same base
decay exponent. The endpoint audit must nevertheless preserve this
quantifier: arbitrary target order/exponent is obtained by selecting a
finite, target-dependent source derivative order, not from one fixed
finite-regularity estimate.

#### E. Residual update: exact local closure

`meanStage_residual_uniform` is now confirmed to be a local additive
update. It derives the new residual bound by combining the old residual
bound with the mean-cross increment bound
`LocalizedMeanInteraction.uniform_realMeanCross_class`. The increment
bound uses the increment triple, uniform velocity bounds, localized
normal/frequency/angular controls, and off-core vanishing. The identity
for the updated residual block is supplied by
`HarmonicMeanInteraction.residualBlock_axisymmetric_alias_update`;
the coefficient increment is band-limited at zero. The wrapper
`meanStages_residual_gain` first composes temporal and rank increments,
then instantiates this local update with the final-block velocity bound.

This is algebraic/additive closure once the localized interaction
hypotheses are available. The analytic burden remains in the construction
of those localized wave bounds and the four actual block estimates.

#### T2 status after this pass

The previous opaque middle layer has been materially reduced:
- per-label harmonic covariance now has an explicit finite Fourier /
  bilinear weighted-mean proof;
- cross-label cancellation now has an explicit slot-window disjointness
  proof;
- temporal alias transport now exposes its source, zero-mass, inverse,
  and bounded-index steps;
- pressure alias now exposes the radial source, measured-mass
  normalization, compact localization, and finite-jet cost;
- residual update is identified as additive closure under localized
  interaction estimates.

Still outstanding for a complete T2 graph:
1. The actual constructor chain for the particular and signed
   `UniformWaveClass` block estimates, including every coefficient,
   phase, support, and localized normal/frequency/angular premise.
2. The transitive closure of `radialSource_mem` and its operator,
   base, cumulative, and covariance inputs.
3. The full proofs producing `PrimitiveData.axial_reconstructed`,
   `PrimitiveData.source`, and their physical regularity/support/
   periodicity hypotheses.
4. The actual construction of the localized interaction bounds and
   off-core vanishing used by `meanStage_residual_uniform`.
5. Comparison with Lean's elaborated dependency graph, exact endpoint
   closure, and formal-to-target correspondence.

All conclusions above are pinned-source observations of theorem bodies
and theorem applications. They are not yet machine-extracted dependency
certificates. The C endpoint remains uncertified by GATTS-CMI.


### Fourth-level expansion: actual particular and signed block estimates

Pinned upstream remains
`openai/NavierStokesAndEuler@f9e8bc5b38b6e212696e8a30e3e91517af887bbd`.
This pass inspected `ActualParticularCycleData.lean`,
`ActualParticularStageControls.lean`, `ActualParticularMeanGain.lean`,
`ActualCurrentParticularBounds.lean`, `ActualCyclePreservation.lean`,
and `ActualSignedCommonDynamics.lean`.

#### A. Particular block input classes are derived from the incoming invariant

The actual particular data record contains, among other fields:
- velocity coefficient `UniformWaveClass` bounds at exponent (1/2+σ);
- pressure coefficient `UniformWaveClass` bounds at exponent (1+σ);
- smoothness of velocity/pressure coefficients;
- Gaussian bounds, solenoidality, angular smoothness, periodicity,
  and physical support.

The velocity and pressure estimates are constructed by
`ActualParticularCycleData.amplitude_bounds` and
`pressure_bounds`. Both invoke
`ActualParticularStageControls.assembled_bounds` with the incoming
invariant's carrier preservation, native input support, residual bounds,
and residual-band data. The returned native-strip classes are reindexed
to the actual cycle labels, normalized to the initialization envelope,
and transported to the literal output blocks by `block_eq_output`.

The lower-level `assembled_bounds` itself delegates to
`associated_assembled_bounds`, then uses `associated_wave_return`.
This is the remaining quantitative construction frontier: the present
pass has identified the exact constructor and its premises, but has not
expanded the associated-coordinate assembly and its analytic estimates.

#### B. Native source class and actual current physical jets

The incoming invariant's residual field is converted by
`ActualParticularCycleData.native_residual` into a
`UniformVelocity` class for the native residual block. The source
`ActualParticularStageControls.current_source_class` then applies
`ActualParticularControl.residualSource_uniform` to the actual carrier,
Gaussian, and alias blocks, and pulls the parameter strip back to the
source strip.

For each nonzero mode, `ActualParticularCycleData.native_raw_class`
uses `common_bounds` with carrier preservation, input support, the
geometric threshold, and this native source class. It then weakens the
envelope using the proved envelope upper bound.

The physical current-potential estimate is not just a re-labeled
invariant field. `ActualCurrentParticularBounds.current_potential_mode_bound`
and `current_pressure_mode_bound`:
1. derive native potential/pressure jet bounds from the native source
   class and actual support;
2. transfer those estimates through the selected polar chart using
   vector/scalar physical-chart bounds;
3. compare native and physical radial scales on the valid annulus;
4. use the exact local-germ identity to transfer derivatives to the
   physical current mode; and
5. outside the annulus, use the support theorem's zero-germ result.

This closes the theorem-level route from the incoming residual invariant
to the actual physical current-mode jets used in the glued stage
estimates. The internal closure of `actual_native_potential_bound`,
`actual_native_pressure_re_bound`, and `common_bounds` remains open.

#### C. Signed block estimates are derived from the first update

The actual cycle's signed stage is downstream of the particular
mean-gain update:

- `ActualParticularMeanGain.postParticular_gain` constructs a
  `Result` from the particular inputs. It derives covariance,
  moving-covariance witnesses, the post-particular primitive state,
  pressure/cumulative bounds, theta and axial residual classes,
  debt, and the signed request. It calls `waveStage_mean_gain`
  with the incoming primitive/cumulative/debt data and the actual
  particular covariance.
- `ActualCyclePreservation.waveData_of_particular` packages the
  particular data and this first-update result into `WaveData`.
  In particular, the signed block estimates are not independent
  assumptions added beside the particular estimates.
- `signed_block_bounds` delegates to
  `ActualSignedOutputBounds.actual_block_bounds`, using the
  post-particular primitive, reconstruction identity, theta, and
  axial estimates. It yields the signed tangent, signed velocity,
  signed pressure, signed curl, and signed good-block bounds at their
  stated exponents.
- `signed_linear_bounds` invokes
  `ActualSignedCommonDynamics.actual_linearGood_bounds`.
  Its premises are the post-particular primitive, reconstruction
  identity, theta/axial mean classes, and exact same-carrier identity
  between the before-signed and signed blocks. The theorem derives the
  linear-good bound with the explicit (3κ) loss.

The signed covariance input is therefore connected to the first update
and the signed block estimates to the resulting physical mean state.
The lower-level proofs of `ActualSignedOutputBounds.actual_block_bounds`
and `ActualSignedCommonDynamics.linearGood_bounds` still require
their own full dependency expansion.

#### D. Consequence for the covariance and residual branches

The preceding covariance audit can now be connected to its actual
particular input: the particular block classes originate in the
incoming analytic invariant through `assembled_bounds`; the first
update creates the post-particular primitive and moving covariance;
the signed output bounds are then derived from that updated state.
The two actual block families are thus not merely arbitrary families
satisfying convenient Fourier hypotheses.

The proof graph is still incomplete because the source of the
incoming invariant, associated assembly bounds, native source estimates,
and signed output estimates have not all been transitively closed.
The current source audit establishes theorem-level construction links,
not a complete dependency graph.

#### Updated T2 frontier

Newly exposed exact dependencies:
- incoming invariant → carrier/support/residual → assembled particular
  velocity and pressure bounds → actual particular block classes;
- incoming residual → native residual → current source class →
  common/native raw class → native physical jets → physical chart
  conversion and support-based zero extension;
- actual particular inputs → first mean-gain result → post-particular
  primitive/covariance → signed output block estimates;
- post-particular primitive + theta/axial classes + same-carrier
  identity → signed linear-good estimate.

Remaining:
1. Expand `associated_assembled_bounds` and the native
   `common_bounds` / source regularity chain.
2. Expand the native potential/pressure jet theorems and their
   physical chart conversion premises.
3. Expand `ActualSignedOutputBounds.actual_block_bounds` and
   `linearGood_bounds`.
4. Trace the actual incoming invariant's base and induction
   constructors down to the initial data.
5. Compare the resulting source-derived graph with Lean's elaborated
   dependencies and establish exact terminal closure.

No T2 completeness or C endpoint certificate is claimed.
