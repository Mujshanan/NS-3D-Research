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


## Additional expansion: stage-estimate and force construction

A further source read expands two of the previously opaque inputs.

### Actual stage-estimate construction

`ActualStageEstimates.stageEstimates_of_representations` builds the complete
`MixedCandidateAssembly.StageEstimates` record from:

- the represented raw bounds of the actual cycle inputs;
- smoothness of the potential, direct, and pressure representatives;
- the iteration-ledger gain and its monotonicity/tendency properties;
- the potential, direct, and pressure loss budgets;
- the finite-background estimate; and
- the finite residual-rate estimate.

The finite-background proof calls `background_from_representations` with the actual initial temporal, rank, and angular inputs. The finite-residual proof calls
`ActualCycleResidualBounds.finite_residual_rates` using the broad invariant of the actual preserved cycle and the supplied physical residual data.

The actual initial temporal and rank inputs are not opaque parameters: they are built by `MeanInput.ofMoving` from the constructed moving mean families, moving-class proofs, and native-jet bounds. In particular, the temporal input uses `initialTemporal_moving` and `initialTemporal_nativeJets`. The cycle temporal adapter similarly derives native jets from a source `MeanClass` hypothesis via `cycleTemporal_nativeJets`.

This identifies the stage-estimate route more precisely, but the full proof closure of `represented_raw_bounds`, `background_from_representations`, and `finite_residual_rates` remains to be enumerated.

### Force construction

`CandidateConsequences.mixed_exists_force_with_consequences` calls
`MixedPeriodicAssembly.exists_candidate_force` with the smooth mixed fields,
vanishing joint residual jets, away-extension witnesses, divergence control,
and the axis blow-up estimate. It then derives the consequences package,
the Sobolev blow-up conclusion, full force-jet decay, and boundary-jet identity.

Thus the force is constructed from the candidate fields and residual data;
it is not supplied as an unverified external input.

## Updated T2 boundary

The source trace now contains the principal construction applications through:
finite-stage schedule selection, three away-extension constructions, angular divergence,
origin blow-up, and force production. The next unresolved construction layer is the
complete dependency closure of the actual stage-estimate record and its physical
residual data. No claim of transitive completeness is made.


## Deeper expansion: actual glued bounds and physical residual data

The fixed-run stage-estimate constructor is
`GluedStageEstimates.actualStageEstimates`. It reduces the estimate record to
four concrete inputs:

1. smoothness of the actual glued current potential and pressure;
2. quantitative bounds for those two fields;
3. the exact representation identities connecting the glued fields and the mixed
   candidate sequences; and
4. physical residual data for every finite correction-cycle prefix.

### Current potential and pressure bounds

The current fields are defined from the actual preserved cycle state via
`ActualValidBandWaves.gluedPotential` and
`ActualValidBandWaves.gluedPressure`.

The quantitative route is:

- `ActualCurrentParticularBounds.current_potential_mode_bound` and
  `current_pressure_mode_bound` give per-mode estimates from the stored
  `ActualParticularCycleData.Invariant`.
- `GluedStageEstimates.localPotential_bound_of_modes` and
  `localPressure_bound_of_modes` sum the mode constants, retaining the
  explicit geometric factor 2250.
- `CurrentParticularLabelBounds.localPotential_jet_bound_of_invariant` /
  `localPressure_jet_bound_of_invariant` transfer the invariant to the finite
  harmonic sums.
- `ActualValidBandWaves.compatible` supplies the valid dyadic band compatibility.
- `GluedStageEstimates.glued_bound_of_local` transfers the local estimates to
  the actual glued representatives without a chart-count factor.
- `current_potential_bound` / `current_pressure_bound` weaken the exponent
  and loss using the iteration-ledger gain and fixed loss inequalities.

The signed and mean contributions are then added by
`GluedStageEstimates.potential_bound` /
`pressure_bound`. The direct angular term is bounded by the native angular
mean input. `Representations.potential_bound`,
`direct_bound`, and `pressure_bound` transport these results to the exact
candidate sequences using the six field-identification hypotheses.

### Residual physical data: not an external axiom

The physical-data record is
`ActualCycleResidualBounds.PhysicalData`, an abbreviation for
`ActualCycleResidualBounds.PhysicalFields`. It contains local smoothness,
pressure differentiability, velocity and pressure germ identities with the
cycle's physical realization, and exterior agreement with the base fields.

The candidate module constructs it in
`ActualCandidateAssembly.physicalData` by applying
`ActualPhysicalPrefixFields.physicalFields_all` to:

- `stageRealizations`: exact chartwise realization identities for potential,
  direct, and pressure stages;
- `exteriorStages`: exterior agreement for the constructed stages;
- the twice-residual-scale inequality;
- the three stage smoothness proofs; and
- `ActualCandidateConstruction.cycle_representation`.

The residual-rate theorem `ActualCycleResidualBounds.finite_residual_rates`
then uses the actual cycle invariant and each physical-data record. Its inner
`Invariant.residual_jetRate` obtains a state realization, invokes
`selected_residual_jetRate` on the selected geometry, and weakens the rate
using the iteration-ledger gain inequality. Thus the physical-data witness is
constructed from the actual stages; it is not a free endpoint assumption.

### Background estimate

`stageEstimates_of_component_bounds` obtains the finite-background estimate
from `MixedFiniteBackground.mixed_background_from_initial`. Its inputs are
the endpoint sublevel geometry, smoothness and raw bounds of the potential and
direct sequences, nonnegative gain, and the represented initial rate.
The actual initial rate is supplied by
`represented_initial_rate` using the constructed moving temporal, rank, and
angular mean inputs.

### Exact fixed-run dependency chain

`ActualCandidateAssembly.estimates`
→ `GluedStageEstimates.actualStageEstimates`
→ `stageEstimates_of_component_bounds`
→ `Representations.represented_raw_bounds` and finite-background/residual
  constructions
→ current glued bounds + signed/mean bounds + physical prefix data.

The source has now exposed the principal analytic interfaces and their
construction routes. It has not yet expanded every per-mode estimate,
mean-class derivation, cycle invariant preservation step, or chartwise
physical realization into a closed transitive graph. Those remain T2
subgraphs, not certified edges by import alone.


## Closure of the physical-prefix and cycle-invariant branch

The physical-data construction is now expanded one layer further.

### Physical prefix realization

`ActualPhysicalPrefixFields.physicalFields_all` is a direct specialization of
`physicalFields_of_stages` to every correction-cycle index. For each index,
the latter constructs the five fields of `PhysicalFields`:

- local velocity smoothness follows from smoothness of the uncut mixed velocity;
- pressure differentiability follows from smoothness of the finite pressure prefix;
- the velocity germ follows from the cycle representation and the stage realization;
- the pressure germ follows from the same cycle representation;
- exterior agreement follows from `ActualExteriorPrefix.ExteriorStages.prefix_exterior`.

The inputs to `physicalFields_all` are exactly the chartwise
`StageRealizations`, exterior-stage identities, the scale-floor inequality,
smoothness of all three stage sequences, and a `CycleRepresentation` witness
for each iterate.

### Cycle invariant generation

The actual iterate invariant is not postulated independently at every index.
`ActualCyclePreservation.state_runInvariant` proves it by induction:

- base case: `initial_runInvariant`;
- successor: `next_runInvariant`, which derives the next invariant from the
  previous run invariant and the particular-cycle data.

The resulting `RunInvariant` exposes analytic, coherent, and periodic
components. Its analytic component is `state_invariant`, and its coherent
component is `state_coherent`. The residual-rate route uses the analytic
component; glued-band compatibility uses coherence.

The cycle representation itself is generated by
`ActualCandidateConstruction.cycle_representation`, using the initial-state
representation, fixed signed-carrier preservation, and
`CycleState.iterate_representation`.

### Remaining unresolved subgraphs

This closes the *interface construction* for physical residual data, but not
the complete analytic proof beneath it. In particular, T2 still needs exact
transitive enumeration of:

- `initial_runInvariant` and `next_runInvariant_of_particular`;
- the particular-cycle data and its native source-class bounds;
- `ActualExteriorPrefix.ExteriorStages` and its prefix-exterior theorem;
- chartwise `StageRealizations` and the stage smoothness proofs;
- per-mode current potential/pressure estimates and their invariant inputs.

The graph can now distinguish a genuinely constructed physical-data witness
from a free assumption, while keeping the deep analytic subgraphs explicitly
open.


## Further closure: cycle-invariant and per-mode estimate interfaces

This pass resolves the next layer of the two remaining analytic branches, while
keeping their own prerequisite graphs open.

### What the cycle invariant actually contains

In `ActualParticularCycleData.lean`, `Invariant σ x` is an abbreviation for
`CycleAnalyticInvariant` on the fixed geometry, common context, tangent block,
envelope, refined carrier, and cycle state. It is not a bespoke endpoint axiom.
The analytic invariant supplies, among other fields, carrier preservation,
input-support control, residual bounds, oscillation regularity/periodicity, and
the hypotheses consumed by the particular-cycle estimates.

`ActualCyclePreservation.RunInvariant` is a conjunction of three separately
tracked propositions:

- `Invariant σ x` (analytic);
- `ActualCycleCoherence.Coherent x` (coherent label/core coverage);
- `ActualCyclePeriodicity.Periodic x` (periodicity).

The induction is explicit:

1. `initial_runInvariant` uses `initial_invariant`,
   `ActualCycleCoherence.initial`, and `ActualCyclePeriodicity.initial`.
2. `particularData` calls `ActualParticularCycleData.actual_data`.
3. `actual_data` constructs its fields using the named constructors
   `amplitude_bounds`, `pressure_bounds`, `coefficients_smooth`,
   `pressure_coefficients_smooth`, `gaussian_coefficients_smooth`,
   `solenoidal`, `gaussian_bounds`, `field_regular`,
   `pressure_field_smooth`, and `linear_bounds`. Its periodicity and
   support fields come from `field_regular`; they are not separately
   assumed at the call site.
4. `waveData_of_particular` combines the particular data with
   `ActualParticularMeanGain.postParticular_gain`, then obtains signed-block
   bounds and the signed smoothness, support, periodicity, and coefficient
   fields needed by `CorrectionAnalyticStep.step`.
5. `next_runInvariant_of_particular` constructs the successor analytic
   invariant using `stepResult_of_particular`, coherence using
   `ActualCycleCoherence.step` and the wave-data/core-cover facts, and
   periodicity using `ActualCyclePeriodicity.step`.
6. `state_runInvariant` performs ordinary induction over the actual cycle
   index, rewriting `sigma_succ` and `state_succ`, and applying the
   admissibility bound for the current iteration.

Consequently, the invariant is generated recursively from the initialized
state and a proved one-step preservation argument. This is stronger than
merely passing an arbitrary invariant at every index. It is not yet a closed
T2 graph: the initial invariant, the individual analytic fields in
`actual_data`, the post-particular gain, and the internals of
`CorrectionAnalyticStep.step` still require their own dependency expansion.

### Per-mode current potential and pressure estimates

The two physical mode estimates have a more explicit chain than the previous
summary showed.

For each nonzero mode (j), `current_potential_mode_bound` and
`current_pressure_mode_bound` start from the analytic invariant and derive:

- carrier preservation via `ActualParticularCycleData.preservesCarriers`;
- native input support via `ActualParticularCycleData.native_inputSupport`;
- a native source class via `ActualParticularCycleData.native_source_class`;
- a native modulated estimate via `actual_native_potential_bound` or
  `actual_native_pressure_re_bound`;
- a chart-to-physical estimate via `vector_chart_physical_bound` or
  `scalar_chart_physical_bound`.

The native source class itself is obtained from
`ActualParticularStageControls.current_source_class` applied to
`native_residual H). The latter is the invariant's residual information
reindexed into the native current-stage representation. The native estimate
then passes through `native_modulated_bound`, with the coefficient class and
common-control-or-zero bounds. The physical chart step treats points inside
the current annulus by selecting a valid chart and transporting derivative
bounds; outside that annulus, the current mode vanishes by the support
zero-germ theorem. Thus the physical estimate is not simply asserted on all
space-time points.

The label-sum wrappers
`CurrentParticularLabelBounds.localPotential_jet_bound_of_invariant` and
`localPressure_jet_bound_of_invariant` combine these mode bounds with
smoothness of the current modes and the finite harmonic-sum estimate. The
explicit factor 2250 remains in the bound. `GluedStageEstimates` then sums
over the finite residual-band mode set and transfers the local result to the
actual glued representatives.

This establishes the principal data flow from the cycle invariant to each
current mode and from modes to the local label sum. It does not yet close the
subgraph beneath `native_residual`, `current_source_class`,
`native_modulated_bound`, the coefficient-class estimates, or the chart
transport lemmas. These are the next exact T2 expansion targets.

### Exterior stages and chartwise realizations

The two physical-prefix inputs also have explicit constructors:

- `ActualCandidateAssembly.exteriorStages` proves the five fields of
  `ActualExteriorPrefix.ExteriorStages`. Stage zero agrees with the slow
  base because the initial potential/pressure vanish on the exterior;
  positive potential and pressure stages vanish there; and every direct
  angular stage vanishes there.
- `ActualCandidateAssembly.stageRealizations` proves potential, direct,
  and pressure chartwise identities by splitting the stage index into zero
  and successor cases. The zero cases use the zeroth-stage chart identities;
  successor cases use the positive-stage chart identities and the direct
  mean-cycle input.
- `ActualCandidateAssembly.physicalData` passes those records, the
  twice-residual-scale inequality, all three stage-smoothness proofs, and the
  cycle representation to `ActualPhysicalPrefixFields.physicalFields_all`.

The prefix theorem `ActualExteriorPrefix.ExteriorStages.prefix_exterior`
then reduces exterior agreement of every finite uncut prefix to the primitive
stage identities by finite-sum algebra. This part of the interface is
constructed, but the proof graphs beneath the stage smoothness and the
individual chart identities still need enumeration.

### Current T2 boundary after this pass

The audit now has source-level construction routes for:

- recursive analytic/coherent/periodic cycle invariants;
- particular-cycle data and its listed output fields;
- per-mode native-source-to-physical estimates;
- finite label-sum bounds;
- exterior-stage identities;
- chartwise stage realizations; and
- physical residual data for every finite prefix.

Still not established:

1. transitive closure of the initial invariant and every field constructor in
   `ActualParticularCycleData.actual_data`;
2. closure of the residual-to-native-source and coefficient-class estimates;
3. closure of the modulated-to-chart-to-physical derivative lemmas;
4. closure of the stage smoothness and mean-cycle chart identities;
5. exact dependency completeness, edge witnesses, and rank checking in the
   GATTS T2 formal graph.

**Status remains partial source audit.** These findings strengthen the evidence
that the C candidate and its physical residual inputs are constructed inside
the Lean development; they do not establish a complete T2 certificate, a
manuscript-to-code correspondence proof, or the C endpoint's independent
validity.


## Native residual and modulated-mode estimate: next dependency layer

The native residual estimate is not a separate premise. In
`ActualParticularCycleData.native_residual`, the proof takes each residual
field from the incoming analytic invariant (`H.residual i j hj`), reindexes
the label type to the native stage-label convention, and transfers its
weight, smoothness, and quantitative bounds. The native source is then
identified exactly with the residual source of the particular state by
`native_source_pull`; its smoothness is obtained by composing the invariant's
source-smoothness result with the smooth associated-point map.

The source also proves the support behavior needed by the native estimates:

- `native_source_exterior` uses the invariant's input-support condition and
  refined-carrier geometry to show the residual source vanishes outside the
  active radial annulus;
- `native_source_boundary` extends this vanishing to radial faces using
  smoothness and the zero-on-exterior result;
- `native_raw_boundary` and `native_pressure_boundary` transfer source
  vanishing through the wave-copy operators;
- `native_common_boundary` sums the frequency modes and proves both common
  amplitude and pressure vanish on the radial boundary.

In `ActualCurrentParticularBounds.native_modulated_bound`, the proof takes
the native source class, obtains a chart bound from `native_source_bounds`,
and combines it with positive jets of the actual weighted phase from
`ActualCurrentCarrierJets.weightedPhase_positive_jets_controlPatch`.
The product/chain-rule estimate is explicit in
`smul_mode_jet_bound_local`; the exponent and scale losses are then
collected by `mode_majorant_factorization`. Outside a control patch, the
coefficient has a zero germ and the estimate follows from that vanishing.
The actual potential and pressure coefficients are identified with these
character-weighted native fields by
`actual_nativePotential_eq_character` and
`actual_nativePressure_eq_character`.

This narrows the unresolved part: the high-level residual-to-mode route is
now explicit, but the proof closure still depends on the internal construction
of the invariant fields `H.residual`, `native_source_bounds`,
`weightedPhase_positive_jets_controlPatch`, and the geometric/chart
transport lemmas. Those are substantial mathematical dependencies and must
be expanded before claiming exact T2 closure.

## Initial invariant base

The induction base is concretely
`ActualCyclePreservation.initial_invariant`, which delegates to
`ActualCoreSupport.initial_invariant` for the literal initialized state.
`initial_runInvariant` combines this analytic base with
`ActualCycleCoherence.initial` and `ActualCyclePeriodicity.initial`.
This identifies the base theorem but does not yet audit the internal
construction of the initial core-support invariant.


## Initial-state invariant: field-by-field base audit

The initial analytic invariant is itself assembled as a record in
`ActualInitialization.initial_invariant`. Its fields are explicitly supplied
by the initialized construction: representation, band limits, coefficient
symmetries, source band, zero modes, carrier, phase/frequency/angular
conditions, coefficient smoothness, solenoidality, uniform wave/pressure/
difference bounds, cumulative and covariance estimates, residual and mean
bounds, mean hypotheses, debt and primitive bounds, reconstruction, zero
masses, oscillation and pressure regularity, periodicity/support, Gaussian
flatness/mean, alias coefficients, axis flatness, and base angular data.

`ActualCoreSupport.initial_invariant` does not rebuild these fields. It uses
a record update on `ActualInitialization.initial_invariant`, replacing only
the `inputSupport` field with the stronger refined-carrier support proof.
That support proof is built by
`HarmonicSourceSupport.InputSupportOn.of_fields` from the literal initialized
primary velocity, pressure, and Gaussian velocity vanishing results, together
with the nonzero angular-mode condition and the zero-mode identity.

The induction base therefore has a precise dependency split:

- the broad analytic invariant is the initialized record above;
- the refined support strengthening is a separate, explicit geometric/
  coefficient-vanishing proof;
- initial coherence is built from the initial overlap state, block-band
  coherence, and alias-axis coherence;
- initial periodicity is supplied by the seed velocity, pressure, and
  Gaussian periodicity theorems.

This closes the *record assembly* at the base, not the transitive proofs of
all listed initialized fields. In particular, the residual, mean, debt,
primitive, covariance, and oscillation estimates still need individual
source-to-manuscript and dependency audits before they can be treated as
certified T2 subgraphs.


## Initial invariant and particular-cycle constructor closure (new)

The initial analytic invariant constructor was audited field-by-field at the
pinned upstream revision. The accepted support-strengthened invariant is
`ActualCoreSupport.initial_invariant`, a record update of
`ActualInitialization.initial_invariant` replacing only `inputSupport`.
The remaining fields are reused from the original literal initialization.

The Lean ledger now enumerates all **36** fields of the
`CycleAnalyticInvariant` constructor and maps each to its source file and
constructor expression. It separately records that `inputSupport` comes
from `ActualCoreSupport.initial_inputSupport`, not the weaker pre-update
field. Lean checks that the enumeration has no duplicates, contains exactly
36 entries, and that the source map projects to precisely that enumeration.

The cycle-step particular data record was also enumerated. Its **12** fields
are constructed by `ActualParticularCycleData.actual_data` from:
- the incoming analytic invariant `H`;
- the separately maintained periodicity invariant `T`;
- the geometric threshold hypothesis `hN`.

The constructor calls the explicit field builders
`amplitude_bounds`, `pressure_bounds`, `coefficients_smooth`,
`pressure_coefficients_smooth`, `gaussian_coefficients_smooth`,
`solenoidal`, `gaussian_bounds`, `field_regular`,
`pressure_field_smooth`, and `linear_bounds`. The single
`field_regular` result supplies the angular-smooth field, periodicity, and
support components. These are not twelve independent assumptions supplied
to the top-level run.

The existing `RunInvariant` induction then uses:
`initial_runInvariant` at stage zero, and
`next_runInvariant` at each successor. The successor obtains particular
data, converts it to `WaveData`, constructs the analytic step result, and
uses the separate coherence and periodicity preservation theorems.

**Scope:** the new Lean checks prove exact enumeration and non-duplication
inside these source ledgers. They do not yet prove that the textual constructor
locators match a cryptographically authenticated upstream checkout, nor do
they expand every field builder into its transitive mathematical premises.
The next frontier is the ten particular-data field builders and the
`CorrectionAnalyticStep.step` preservation dependencies.


### Particular amplitude/pressure estimate branch

A typed finite subgraph now records the construction of the two quantitative
particular-data fields `amplitude` and `pressure`.

Both are obtained from `ActualParticularStageControls.assembled_bounds`.
That constructor is supplied with the incoming invariant's carrier,
input-support, and residual information, plus the residual-band data and the
geometric threshold. The source trace identifies the relevant projections:
`.1` for amplitude and `.2.1` for pressure, followed by label reindexing
and the exact `block_eq_output` identification.

The lower native-input dependencies are explicitly separated:
- `preservesCarriers` is derived from the incoming invariant's carrier field;
- `nativeInputSupport` is derived from its strengthened input-support field;
- `nativeResidual` is derived from its residual field.

The native modulated-jet estimate is separately recorded with its five
immediate ingredients: native source bounds, weighted-phase positive jets,
the control-patch/eventual-zero split, the local product-jet estimate, and
the mode-majorant factorization. In particular, the phase-jet estimate is
not being treated as an unproved regularity assumption; the source theorem
`weightedPhase_positive_jets_controlPatch` derives it from the actual
weighted phase on the retained control patches.

Lean checks strict rank decrease and nonempty source/application locators for
this finite subgraph. This still does not close the native-source bound or
the local product-jet estimate transitively. The source strings remain
provenance annotations, not theorem terms.


### Native source, support, and regularity expansion

The native-source path is now traced beyond the earlier interface summary:

- `native_residual` reindexes the incoming analytic invariant's
  `H.residual i j hj` bounds and smoothness into the native label ordering.
- `native_source_class` applies
  `ActualParticularStageControls.current_source_class` to that residual.
- `native_inputSupport` transports the invariant's strengthened
  `H.inputSupport` through the refined-carrier-to-broad-carrier inclusion.
- `native_raw_class` uses `common_bounds` with carrier preservation,
  native input support, the geometric threshold, and the native source class;
  it then weakens the envelope using `native_envelope_le_one`.
- `native_corrected_smooth` invokes the regularity theorem for the corrected
  particular amplitude using the native phase, raw class, and common-boundary
  conditions.
- `native_pressure_smooth` and `native_gaussian_smooth` invoke the
  corresponding full-strip regularity results from their native classes and
  boundary conditions.
- `native_source_smooth` rewrites the source by `native_source_pull`,
  applies `ActualCycleCoherence.source_smooth`, and transports through the
  smooth associated-coordinate map.
- The finite physical block regularity then assembles modewise smoothness,
  periodicity, and support into the actual particular field.

A typed native dependency subgraph was added to the Lean ledger. It checks
rank decrease and nonempty locators for the recorded edges. It is still a
partial source trace: the full transitive proofs behind `common_bounds`,
`current_source_class`, `particular_corrected_smooth`, and the boundary
lemmas have not yet been expanded into complete dependency closures.


### Run-invariant induction and preservation split

The actual cycle invariant has three distinct components:
`RunInvariant.analytic`, `RunInvariant.coherent`, and
`RunInvariant.periodic`. The successor constructor does not collapse these
into one opaque preservation claim:

- Analytic: `stepResult_of_particular`, which builds
  `stepData_of_particular` from `waveData_of_particular` and invokes
  `CorrectionAnalyticStep.step`.
- Coherence: `ActualCycleCoherence.step`, using the incoming coherence,
  analytic invariant, particular wave data, and the core-cover argument.
- Periodicity: `ActualCyclePeriodicity.step`, using the incoming periodicity
  together with the analytic invariant and the particular/signed coefficient
  periodicity lemmas.

The induction `state_runInvariant` uses `initial_runInvariant` at zero and
`next_runInvariant` at successors. This confirms the proof architecture
really does preserve the three state components separately.

A typed finite ledger for this constructor split and the induction step has
been added. Lean checks its rank decrease and source-locator fields. The
analytic preservation subgraph is still only traced to the
`CorrectionAnalyticStep.step` interface; its complete internal dependency
graph remains open. The coherence and periodicity subgraphs also require
their modewise preservation lemmas to be expanded before the global C
dependency graph is complete.


### Analytic StepData and StepResult constructor audit

The next analytic transition interface has now been enumerated as well.
`stepData_of_waves` constructs all **20** fields of
`CorrectionAnalyticStep.StepData`: wave data; primary band and proof;
envelope bounds; refined carrier cells and closure; normal, frequency, and
angular estimates; the signed assembly and its label/support identities;
primary smoothness and periodicity; rank geometry; tail start; and the
cross-tail identity.

The source ledger records the actual constructor expressions, including
`ActualCycleAssembly.assembly`, `assembly_supports`,
`core_normal`, `core_frequency`, `core_angular`,
`family_primary_smooth`, `family_primary_periodic`,
`rank_geometry`, and
`ActualSignedMeanBinding.family_requested_cross_tail`.

The analytic step returns **eight** fields in `StepResult`: the next
analytic invariant, temporal and rank increment bounds, pressure increment,
velocity and pressure coefficient increments, and the two after-signed mean
residual bounds. The Lean ledger checks the exact 20-field and 8-field
enumerations and non-duplication.

This is constructor bookkeeping, not a proof of the internals of
`CorrectionAnalyticStep.step`. That theorem's proof remains a large
subgraph involving covariance increments, signed mean gain, rank geometry,
temporal reconstruction, and error/debt bookkeeping. Its complete internal
T2 closure is still outstanding.


### Internal analytic-step proof spine (pinned-source audit)

Inspected directly at upstream
`openai/NavierStokesAndEuler@f9e8bc5b38b6e212696e8a30e3e91517af887bbd`,
files `NavierStokes/CorrectionAnalyticStep.lean` and
`NavierStokes/ActualCyclePreservation.lean`.

The actual factory chain is:

1. `particularData` calls
   `ActualParticularCycleData.actual_data` with the incoming analytic
   invariant, periodicity, geometric threshold, and admissible exponent.
2. `waveData_of_particular` builds the actual `WaveData`. It constructs
   `ActualParticularMeanGain.Inputs`, obtains
   `ActualParticularMeanGain.postParticular_gain`, then assembles signed
   block, Gaussian, smoothness, solenoidal, support, periodicity, and
   linear-interaction evidence.
3. `stepData_of_waves` constructs all 20 analytic `StepData` fields.
   The fixed assembly is obtained from
   `ActualCycleAssembly.assembly`; support and label identities come from
   `assembly_supports`; local normal/frequency/angular controls come from
   `core_normal`, `core_frequency`, and `core_angular`; primary
   smoothness/periodicity and rank geometry are supplied by their named
   constructors; the cross-tail identity is discharged by
   `ActualSignedMeanBinding.family_requested_cross_tail`.
4. `stepData_of_particular` composes those two constructors.
5. `stepResult_of_particular` invokes the actual
   `CorrectionAnalyticStep.step` theorem; this is the analytic field of
   `next_runInvariant_of_particular`.

The body of `CorrectionAnalyticStep.step` has the following mathematical
dependency spine (these are actual theorem applications visible in the
pinned source, not inferred from import lists):

- **Particular covariance:** `assembledCovarianceIncrement_mem` produces
  the assembled covariance bound, normalized to
  `hCovP : TensorClass ... (1+σ)`.
- **Signed covariance:** representation of the after-particular field and
  the signed tangent-plus-curl identity feed
  `SignedMeanGain.signed_tensor_bounds`, yielding
  `hCovS : TensorClass ... (1+σ-κ)`.
- **Moving covariance:** `WaveData.covariance_moving` supplies moving-field
  controls for the particular and signed covariance increments.
- **First wave-stage gain:** `waveStage_mean_gain` consumes the incoming
  primitive data, cumulative bounds, debt, and particular covariance to
  produce the intermediate mean estimates and primitive state.
- **Cross-defect closure:** `SignedCrossDefectClass.residual_defects_all_exponents_of_primitive`
  uses the moving cross tensor, the first wave-stage primitive, and the
  fixed-tail `cross_tail` identity to obtain the cross-defect bounds.
- **Temporal/rank reconstruction:** a second `waveStage` call for the
  signed velocity, followed by
  `MeanStageRegularity.temporalStage_primitive` and
  `rankGeometry_for_state`, supplies the temporal and rank geometry
  needed by the mean composition.
- **Mean composition and bookkeeping:** 
  `CrossBasedMeanComposition.CycleParameters.mean_gain_from_waves_of_cross_defects`
  consumes both covariance increments, cross defects, incoming mass/debt
  data, temporal/rank geometry, and fixed scale/index controls. Its outputs
  include temporal/rank increments, pressure, cumulative/debt updates,
  theta/axial residual estimates, and axisymmetric-alias inputs.
- **Alias and final assembly:** 
  `ActualCycleExcluded.nextAxisymmetricAlias_all_powers` transports the
  alias estimate; `assemble` builds the next analytic invariant; and
  `finalBlock_increment_bounds` supplies the velocity/pressure coefficient
  increments. These are exactly the eight fields returned in
  `StepResult`.

This narrows the open T2 frontier: the theorem is not a single opaque
preservation axiom. Its major proof applications are explicit and can be
turned into subgraph nodes. However, this audit does **not** yet expand the
transitive premises of `assembledCovarianceIncrement_mem`,
`signed_tensor_bounds`, both `waveStage` calls,
`residual_defects_all_exponents_of_primitive`,
`mean_gain_from_waves_of_cross_defects`, `nextAxisymmetricAlias_all_powers`,
`assemble`, or `finalBlock_increment_bounds`. Nor does it establish
elaborated-dependency completeness. Therefore this remains a source-level
proof-spine audit, not a completed T2 certificate.


### Second-level analytic-step dependency expansion

Pinned source remains
`openai/NavierStokesAndEuler@f9e8bc5b38b6e212696e8a30e3e91517af887bbd`.
This pass inspected `CorrectionStep.lean`,
`SignedMeanGain.lean`, `CrossBasedMeanComposition.lean`,
`SignedCrossDefectClass.lean`, `MeanStageRegularity.lean`,
`ActualCycleExcluded.lean`, and the actual cycle assembly/binding files.

#### 1. Particular covariance is not a black box

`CorrectionAnalyticStep.step` invokes
`assembledCovarianceIncrement_mem` from `CorrectionStep.lean`.
Its proof rewrites by the exact finite-label representation and applies
`LabelSumBounds.harmonic_covariance_increment_sum_mem`.
The latter receives:
- injective finite labels and a positive level condition;
- continuous localization windows and slot geometry;
- band-limited old and updated harmonic blocks with same-carrier data;
- uniform coefficient bounds derived from nonzero angular modes;
- zero-mode exclusions, nonnegative bounded mask, and supported oscillations.

The actual caller supplies these through the cycle representation,
`ActualPrimaryCovariance`, the actual particular-block constructor,
the residual-band identity, and old/particular support certificates.
This identifies the real analytic inputs behind the first covariance bound.

#### 2. Signed covariance splits into increment and remainder

`SignedMeanGain.signed_tensor_bounds` is a short wrapper around
`incrementTensor_mem` and `remainderTensor_mem`.
The first gives the signed increment exponent (1+σ-κ); the second
gives the stronger remainder exponent (1+σ+17/100+κ).
In `CorrectionAnalyticStep.step`, the actual after-particular
representation and signed tangent-plus-curl identity rewrite these
abstract family tensors as the physical covariance increment.
The signed family's same-carrier, band, support, and coefficient bounds
are supplied by the constructed assembly and the actual signed blocks.

#### 3. First wave-stage gain and its concrete closure

`waveStage_mean_gain` delegates to
`gaugeWaveStage_mean_from_covariance`. The latter:
- obtains regularity of the reconstructed wave-stage mean and covariance
  from `GaugeDebtIncrement`;
- proves the pressure change using
  `gaugeWaveStage_pressure_from_covariance` and the reconstructed-pressure
  identity;
- proves theta and axial residual changes using covariance-change identities
  and the pressure derivative bound;
- updates cumulative bounds and the debt fields.

Thus the first wave-stage output is derived from primitive regularity,
operator/base bounds, cumulative bounds, covariance-class control, and
the fixed-pressure reconstruction identity. The particular input is not
silently assumed to have the desired post-stage estimates.

#### 4. Cross defects are promoted from primitive data

`residual_defects_all_exponents_of_primitive` first converts the supplied
primitive data to the gauge's exact radial interval. It derives moving
regularity of theta and reconstructed axial residuals, then invokes
`residual_defects_all_exponents`. The latter combines the baseline mean
classes with exact agreement of the requested cross tensor after the
finite-head cutoff. The actual tail equality is supplied by
`ActualSignedMeanBinding.family_requested_cross_tail`.
This yields all-exponent cross-defect bounds, rather than assuming a
uniform cross-defect estimate at the endpoint.

#### 5. Four-stage mean composition

`mean_gain_from_waves_of_cross_defects` calls
`fourStage_mean_gain_of_cross_defects`. That theorem has three substantive
phases:
- `gaugeWaveStage_mean_from_covariance` derives the first wave update;
- `bandSignedStage_mean_debt_of_cross_defects` handles the signed update
  using cross-defect bounds and moving tensors;
- `meanStages_constructed` performs temporal and rank mean stages using
  the derived primitive data, rank geometry, scale/index controls,
  normalized rank parameters, and boundary inequalities.

Pressure increments are combined by an explicit additive decomposition.
The result includes temporal/rank increment bounds, cumulative/debt
updates, and the theta/axial estimates used by the next invariant.

#### 6. Temporal/rank and alias reconstruction

The two primitive wave stages are justified by
`MeanStateRegularity.PrimitiveData.waveStage`.
`temporalStage_primitive` constructs temporal-stage primitive data;
`rankGeometry_for_state` derives rank geometry at the temporal state.
The alias theorem `nextAxisymmetricAlias_all_powers` then derives
primitive regularity after signed and rank stages, obtains the actual
cumulative and covariance bounds, and combines the temporal alias,
pressure alias difference, and previous alias. It is a derived estimate,
not a free alias hypothesis.

#### 7. Final coefficient increment bounds

`finalBlock_increment_bounds` is algebraic: it combines the particular
and signed velocity/pressure coefficient classes, weakens the particular
exponent as needed, and proves the exact increment identity by ring
normalization. It does not itself prove the coefficient classes; those
come from the particular and signed block construction.

#### Remaining boundary

This pass exposes the principal second-level theorem dependencies and
the concrete input classes. It still does not expand every lower-level
proof (notably harmonic covariance summation, signed increment/remainder
bounds, gauge debt reconstruction, signed mean debt, mean-stage
construction, and excluded-alias estimates) to their full transitive
closures. It also does not compare this source trace with Lean's
elaborated dependency graph. No T2 completeness or endpoint certificate
is claimed.


### Covariance assembly, final-block bounds, and alias refresh (pinned-source audit)

Additional inspection at
`openai/NavierStokesAndEuler@f9e8bc5b38b6e212696e8a30e3e91517af887bbd`
expands three previously opaque pieces of the analytic step.

**Particular covariance increment.** In `CorrectionStep.lean`,
`assembledCovarianceIncrement_mem` reduces the tensor estimate to
`LabelSumBounds.harmonic_covariance_increment_sum_mem`. Its explicit
premises include:
- injective slot labels and a positive label-level condition;
- continuity of the window map on the strip domain;
- band-limited harmonic blocks and same-carrier correspondence;
- uniform velocity interaction bounds for both block families;
- zero-mode exclusions, nonnegative/bounded partition weights, and
  nonzero angular frequency;
- supported-oscillation witnesses for both families;
- exact representation of the current oscillation as the finite labelled
  field sum.

The theorem derives uniform coefficient controls through
`uniform_coefficients_of_nonzero`, then invokes the harmonic covariance
sum estimate. This identifies a concrete next T2 expansion target:
`harmonic_covariance_increment_sum_mem` and its coefficient/support lemmas.

**Final block.** `finalBlock_increment_bounds` is an elementary
reconstruction lemma, not a hidden analytic estimate. It assumes four
uniform harmonic bounds (particular/signed velocity and pressure blocks),
weakens the particular exponent, adds the signed estimate, and closes by
the exact final-block algebraic identity. The downstream
`meanStages_residual_gain` then combines temporal and rank increment
bounds, final-block velocity control, normal/frequency/angular estimates,
off-core vanishing, and the old residual bound to obtain the next residual
bound. Thus the final-block theorem's analytical burden is upstream in the
four block bounds; its own proof is additive closure.

**Axisymmetric alias refresh.** In `ActualCycleExcluded.lean`,
`nextAxisymmetricAlias_all_powers` is reduced to:
- two moving-field witnesses for the particular and signed covariance
  increments;
- rank geometry and primitive data for the incoming state;
- operator, base, cumulative, covariance, and after-signed axial-residual
  bounds;
- an all-exponents bound for the old axisymmetric alias.

It constructs primitive data for the after-particular state by one
`PrimitiveData.waveStage`, then for the after-signed state by a second
application. It next applies `temporalStage_primitive`,
`rankGeometry_for_state`, and `rankStage_primitive`. The pressure alias
bounds are then obtained for the old and after-rank states through
`GaugeExcludedBounds.pressureAliasState_mean_bounds`; the temporal alias
uses `temporalAliasState_mean_bounds`. The refreshed alias is their
sum/difference with the old alias.

This exposes a useful T2 subgraph: two covariance increments →
two wave-stage primitive transitions → temporal primitive → rank geometry
→ rank primitive → temporal/pressure alias estimates → alias refresh.
The remaining transitive proof obligations lie inside the wave-stage,
temporal/rank, and GaugeExcludedBounds estimate theorems. No claim of
complete T2 edge closure is made.
