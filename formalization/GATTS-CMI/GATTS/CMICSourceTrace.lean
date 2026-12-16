import Std

namespace GATTS.CMI

/--
Declaration-level nodes for the source-observed part of the C endpoint proof.
These are audit identifiers, not imported upstream declarations.
-/
inductive CNode where
  | endpoint
  | comparatorBridge
  | theorem11
  | theorem11WithInitialRest
  | selectedCandidate
  | selectedWitness
  | candidateWitness
  | finiteStageConstruction
  | scheduleExistence
  | awayExtensions
  | angularDivergence
  | originBlowup
  | forceConsequences
  | noGlobalSolution
  | agreesBeforeOne
  | uniqueOnIcc
  | classicalUniqueness
  | pressureFluxBound
  | comparisonClosure
  | comparatorTranslation
  | globalSolutionConversion
  | compactForceDecay
  deriving DecidableEq, Repr, Inhabited

/-- A source-audit edge records the dependent, prerequisite, and locator. -/
structure CSourceEdge where
  dependent : CNode
  prerequisite : CNode
  sourceFile : String
  application : String
  deriving Repr, DecidableEq

/--
The finite set of exact theorem-use edges transcribed from the pinned
source-level audit. The strings identify evidence; they are not proof terms
and do not authenticate upstream elaboration.
-/
def cSourceEdges : List CSourceEdge := [
  ⟨.endpoint, .comparatorBridge, "NavierStokes/ComparatorSolution.lean",
    "exact ComparatorBridge.navier_stokes_breakdown_R3 nu hnu"⟩,
  ⟨.comparatorBridge, .theorem11, "NavierStokes/ComparatorR3Theorem.lean",
    "obtain candidate from NavierStokesR3.theorem_1_1"⟩,
  ⟨.comparatorBridge, .comparatorTranslation, "NavierStokes/ComparatorR3Theorem.lean",
    "apply NavierStokesR3.comparator_of_breakdown"⟩,
  ⟨.theorem11, .theorem11WithInitialRest, "NavierStokes/R3/Theorem.lean",
    "obtain result from theorem_1_1_with_initial_rest"⟩,
  ⟨.theorem11WithInitialRest, .selectedCandidate, "NavierStokes/R3/Theorem.lean",
    "obtain viscosity-one candidate from selected_candidate_one_with_initial_rest"⟩,
  ⟨.theorem11WithInitialRest, .noGlobalSolution, "NavierStokes/R3/Theorem.lean",
    "use CandidateProperties.no_global_solution_one with normalized_global_solution"⟩,
  ⟨.selectedCandidate, .selectedWitness, "NavierStokes/R3/ActualCandidate.lean",
    "destructure ActualCandidateAssembly.selected_witness"⟩,
  ⟨.selectedWitness, .candidateWitness, "NavierStokes/ActualCandidateAssembly.lean",
    "selected_witness := witness selectedBudget selectedThreshold selectedThreshold_geometry"⟩,
  ⟨.candidateWitness, .finiteStageConstruction, "NavierStokes/ActualCandidateAssembly.lean",
    "apply exists_candidate_witness_of_finite_stages"⟩,
  ⟨.finiteStageConstruction, .scheduleExistence, "NavierStokes/GermCandidateAssembly.lean",
    "obtain schedule from StageEstimates.exists_schedule"⟩,
  ⟨.finiteStageConstruction, .awayExtensions, "NavierStokes/GermCandidateAssembly.lean",
    "construct potential, direct, and pressure away extensions"⟩,
  ⟨.finiteStageConstruction, .angularDivergence, "NavierStokes/GermCandidateAssembly.lean",
    "apply spatialCut_angularSum_divergence"⟩,
  ⟨.finiteStageConstruction, .originBlowup, "NavierStokes/GermCandidateAssembly.lean",
    "apply origin_blowup"⟩,
  ⟨.finiteStageConstruction, .forceConsequences, "NavierStokes/GermCandidateAssembly.lean",
    "apply mixed_exists_force_with_consequences"⟩,
  ⟨.noGlobalSolution, .agreesBeforeOne, "NavierStokes/R3/ProblemStatement.lean",
    "contradict global agreement using not_global_agreement"⟩,
  ⟨.agreesBeforeOne, .uniqueOnIcc, "NavierStokes/R3/WholeSpaceUniqueness.lean",
    "call candidate_unique_on_Icc"⟩,
  ⟨.uniqueOnIcc, .classicalUniqueness, "NavierStokes/R3/WholeSpaceUniqueness.lean",
    "call classical_uniqueness_on_Icc in positive-time branch"⟩,
  ⟨.classicalUniqueness, .pressureFluxBound, "NavierStokes/R3/WholeSpaceUniqueness.lean",
    "construct bound with exists_uniform_actual_pressure_flux_bound"⟩,
  ⟨.classicalUniqueness, .comparisonClosure, "NavierStokes/R3/WholeSpaceUniqueness.lean",
    "close with eq_of_pressure_flux_bound"⟩,
  ⟨.comparatorTranslation, .globalSolutionConversion, "NavierStokes/R3/ComparatorBridge.lean",
    "convert hypothetical comparator solution with globalSolutionOfComparator"⟩,
  ⟨.comparatorTranslation, .compactForceDecay, "NavierStokes/R3/ComparatorBridge.lean",
    "derive force condition with forceConditionDecay_of_compact"⟩
]

/-- The graph is exactly the projection of the source-audit edge records. -/
def cSourceGraph : List (CNode × CNode) :=
  cSourceEdges.map fun e => (e.dependent, e.prerequisite)

/-- A rank for the recorded finite subgraph, not for the complete upstream proof. -/
def cSourceRank : CNode → Nat
  | .endpoint => 20
  | .comparatorBridge => 19
  | .theorem11 => 18
  | .comparatorTranslation => 18
  | .theorem11WithInitialRest => 17
  | .selectedCandidate => 16
  | .noGlobalSolution => 16
  | .selectedWitness => 15
  | .agreesBeforeOne => 15
  | .candidateWitness => 14
  | .uniqueOnIcc => 14
  | .finiteStageConstruction => 13
  | .classicalUniqueness => 13
  | .scheduleExistence => 12
  | .awayExtensions => 12
  | .angularDivergence => 12
  | .originBlowup => 12
  | .forceConsequences => 12
  | .pressureFluxBound => 12
  | .comparisonClosure => 12
  | .globalSolutionConversion => 17
  | .compactForceDecay => 17

/-- Every recorded source edge strictly decreases the declared rank. -/
theorem cSourceEdges_rank_decrease :
    ∀ e ∈ cSourceEdges,
      cSourceRank e.prerequisite < cSourceRank e.dependent := by
  decide

/-- Every recorded edge has a nonempty source locator and application note. -/
theorem cSourceEdges_have_textual_witness :
    ∀ e ∈ cSourceEdges,
      e.sourceFile ≠ "" ∧ e.application ≠ "" := by
  decide

/-- The graph contains precisely the edges in the audit ledger. -/
theorem cSourceGraph_is_edge_projection :
    cSourceGraph = cSourceEdges.map
      (fun e => (e.dependent, e.prerequisite)) := rfl

/--
The audit frontier is deliberately excluded from the accepted finite graph.
These branches still need exact dependency expansion and source completeness.
-/
def cOpenFrontier : List String := [
  "ActualInitialization.initial_invariant field proofs",
  "ActualCoreSupport.initial_inputSupport and initial support geometry",
  "ActualParticularCycleData.actual_data field constructors",
  "ActualParticularCycleData.native_residual and source bounds",
  "ActualCurrentParticularBounds.native_modulated_bound",
  "ActualCurrentCarrierJets.weightedPhase_positive_jets_controlPatch",
  "vector_chart_physical_bound and scalar_chart_physical_bound",
  "GluedStageEstimates.actualStageEstimates transitive inputs",
  "stage smoothness and chartwise StageRealizations",
  "pressure recovery and localized comparison helper dependencies",
  "implicit instances, generated dependencies, and axiom/trust audit",
  "formal comparator proposition to external CMI target correspondence"
]

/-- This ledger is not yet a complete T2 certificate. -/
def cSourceTraceCertified : Bool := false

#eval cSourceEdges.length
#eval cOpenFrontier.length
#eval cSourceTraceCertified


/-- Immutable upstream source identity used by this audit ledger. -/
def cUpstreamRepository : String := "openai/NavierStokesAndEuler"
def cUpstreamRevision : String :=
  "f9e8bc5b38b6e212696e8a30e3e91517af887bbd"

/-- The recorded source revision is pinned as a literal. -/
theorem cUpstreamRevision_is_pinned :
    cUpstreamRevision = "f9e8bc5b38b6e212696e8a30e3e91517af887bbd" := rfl


/-! ## Initial analytic-invariant field audit

The accepted initial invariant is the record update in
`ActualCoreSupport.initial_invariant`: it reuses the 35 fields supplied by
`ActualInitialization.initial_invariant` and replaces `inputSupport` with
the strengthened support theorem. The following finite index enumerates all
36 constructor fields and records the source constructor for each.
-/

inductive CInitialField where
  | representation
  | bands
  | realCoefficients
  | inputSupport
  | sourceBand
  | zeroVelocity
  | zeroPressure
  | carrier
  | phase
  | frequency
  | angular
  | coefficientSmooth
  | pressureCoefficientSmooth
  | gaussianCoefficientSmooth
  | solenoidal
  | wave
  | pressure
  | difference
  | cumulative
  | covariance
  | residual
  | mean
  | meanHypotheses
  | debt
  | primitives
  | reconstructed
  | masses
  | oscillationSmooth
  | oscillatoryPressureSmooth
  | oscillationPeriodic
  | oscillationSupport
  | gaussianFlat
  | gaussianMean
  | aliasCoefficients
  | axisFlat
  | baseAngular
  deriving DecidableEq, Repr, Inhabited

structure CInitialFieldSource where
  field : CInitialField
  sourceFile : String
  constructor : String
  deriving DecidableEq, Repr

def cInitialFields : List CInitialField := [
  .representation, .bands, .realCoefficients, .inputSupport, .sourceBand,
  .zeroVelocity, .zeroPressure, .carrier, .phase, .frequency, .angular,
  .coefficientSmooth, .pressureCoefficientSmooth, .gaussianCoefficientSmooth,
  .solenoidal, .wave, .pressure, .difference, .cumulative, .covariance,
  .residual, .mean, .meanHypotheses, .debt, .primitives, .reconstructed,
  .masses, .oscillationSmooth, .oscillatoryPressureSmooth, .oscillationPeriodic,
  .oscillationSupport, .gaussianFlat, .gaussianMean, .aliasCoefficients,
  .axisFlat, .baseAngular
]

def cInitialFieldSources : List CInitialFieldSource := [
  ⟨.representation, "NavierStokes/ActualInitialization.lean", "initialCycleState_represents"⟩,
  ⟨.bands, "NavierStokes/ActualInitialization.lean", "coefficients_band"⟩,
  ⟨.realCoefficients, "NavierStokes/ActualInitialization.lean", "primaryBlock_symmetric; primary_pressure_symmetric; gaussian_coefficients_symmetric"⟩,
  ⟨.inputSupport, "NavierStokes/ActualCoreSupport.lean", "initial_inputSupport"⟩,
  ⟨.sourceBand, "NavierStokes/ActualInitialization.lean", "initialResidualBlock_band"⟩,
  ⟨.zeroVelocity, "NavierStokes/ActualInitialization.lean", "primaryBlock_zeroMode"⟩,
  ⟨.zeroPressure, "NavierStokes/ActualInitialization.lean", "primary_pressure_zero"⟩,
  ⟨.carrier, "NavierStokes/ActualInitialization.lean", "primary_tangent_carrier"⟩,
  ⟨.phase, "NavierStokes/ActualInitialization.lean", "phase_smooth"⟩,
  ⟨.frequency, "NavierStokes/ActualInitialization.lean", "ActualPrimary.chartCoefficients_frequency_pos"⟩,
  ⟨.angular, "NavierStokes/ActualInitialization.lean", "angularMode_ne_zero"⟩,
  ⟨.coefficientSmooth, "NavierStokes/ActualInitialization.lean", "primary_coefficients_smooth_domain"⟩,
  ⟨.pressureCoefficientSmooth, "NavierStokes/ActualInitialization.lean", "pressure_coefficients_smooth_domain"⟩,
  ⟨.gaussianCoefficientSmooth, "NavierStokes/ActualInitialization.lean", "gaussian_coefficients_smooth_domain"⟩,
  ⟨.solenoidal, "NavierStokes/ActualInitialization.lean", "primary_modeSolenoidal"⟩,
  ⟨.wave, "NavierStokes/ActualInitialization.lean", "primary_coefficients_uniform"⟩,
  ⟨.pressure, "NavierStokes/ActualInitialization.lean", "pressure_coefficients_uniform"⟩,
  ⟨.difference, "NavierStokes/ActualInitialization.lean", "difference_coefficients_uniform"⟩,
  ⟨.cumulative, "NavierStokes/ActualInitialization.lean", "initial_cumulative"⟩,
  ⟨.covariance, "NavierStokes/ActualInitialization.lean", "initial_covariance"⟩,
  ⟨.residual, "NavierStokes/ActualInitialization.lean", "initial_residual_uniform"⟩,
  ⟨.mean, "NavierStokes/ActualInitialization.lean", "initial_mean"⟩,
  ⟨.meanHypotheses, "NavierStokes/ActualInitialization.lean", "initial_meanHypotheses"⟩,
  ⟨.debt, "NavierStokes/ActualInitialization.lean", "initial_debt"⟩,
  ⟨.primitives, "NavierStokes/ActualInitialization.lean", "initial_primitive"⟩,
  ⟨.reconstructed, "NavierStokes/ActualInitialization.lean", "initialState_reconstructed"⟩,
  ⟨.masses, "NavierStokes/ActualInitialization.lean", "initial_zeroMasses"⟩,
  ⟨.oscillationSmooth, "NavierStokes/ActualInitialization.lean", "initial_oscillation_smooth"⟩,
  ⟨.oscillatoryPressureSmooth, "NavierStokes/ActualInitialization.lean", "initial_oscillatoryPressure_smooth"⟩,
  ⟨.oscillationPeriodic, "NavierStokes/ActualInitialization.lean", "initial_oscillation_periodic"⟩,
  ⟨.oscillationSupport, "NavierStokes/ActualInitialization.lean", "initial_oscillation_support"⟩,
  ⟨.gaussianFlat, "NavierStokes/ActualInitialization.lean", "gaussian_coefficients_flat"⟩,
  ⟨.gaussianMean, "NavierStokes/ActualInitialization.lean", "initial_gaussian_mean_zero"⟩,
  ⟨.aliasCoefficients, "NavierStokes/ActualInitialization.lean", "fun _ => rfl"⟩,
  ⟨.axisFlat, "NavierStokes/ActualInitialization.lean", "initial_axis_flat"⟩,
  ⟨.baseAngular, "NavierStokes/ActualInitialization.lean", "initial_base_angular"⟩
]

theorem cInitialFieldSources_cover_exactly :
    cInitialFieldSources.map CInitialFieldSource.field = cInitialFields := by
  decide

theorem cInitialFields_nodup : cInitialFields.Nodup := by
  decide

theorem cInitialFieldSources_nodup :
    (cInitialFieldSources.map CInitialFieldSource.field).Nodup := by
  decide

theorem cInitialField_count : cInitialFields.length = 36 := by
  decide

theorem cInitialFieldSources_have_locators :
    ∀ s ∈ cInitialFieldSources, s.sourceFile ≠ "" ∧ s.constructor ≠ "" := by
  decide



/-! ## Particular-cycle data constructor audit -/

inductive CParticularField where
  | amplitude
  | pressure
  | coefficients
  | pressureCoefficients
  | gaussianCoefficients
  | solenoidal
  | gaussian
  | field
  | pressureField
  | periodic
  | support
  | linear
  deriving DecidableEq, Repr, Inhabited

structure CParticularFieldSource where
  field : CParticularField
  sourceFile : String
  constructor : String
  deriving DecidableEq, Repr

def cParticularFields : List CParticularField := [
  .amplitude, .pressure, .coefficients, .pressureCoefficients,
  .gaussianCoefficients, .solenoidal, .gaussian, .field, .pressureField,
  .periodic, .support, .linear
]

def cParticularFieldSources : List CParticularFieldSource := [
  ⟨.amplitude, "NavierStokes/ActualParticularCycleData.lean", "amplitude_bounds H hN"⟩,
  ⟨.pressure, "NavierStokes/ActualParticularCycleData.lean", "pressure_bounds H hN"⟩,
  ⟨.coefficients, "NavierStokes/ActualParticularCycleData.lean", "coefficients_smooth H hN"⟩,
  ⟨.pressureCoefficients, "NavierStokes/ActualParticularCycleData.lean", "pressure_coefficients_smooth H hN"⟩,
  ⟨.gaussianCoefficients, "NavierStokes/ActualParticularCycleData.lean", "gaussian_coefficients_smooth H hN"⟩,
  ⟨.solenoidal, "NavierStokes/ActualParticularCycleData.lean", "solenoidal H hN"⟩,
  ⟨.gaussian, "NavierStokes/ActualParticularCycleData.lean", "gaussian_bounds H hN"⟩,
  ⟨.field, "NavierStokes/ActualParticularCycleData.lean", "(field_regular H T hN).1"⟩,
  ⟨.pressureField, "NavierStokes/ActualParticularCycleData.lean", "pressure_field_smooth H hN"⟩,
  ⟨.periodic, "NavierStokes/ActualParticularCycleData.lean", "(field_regular H T hN).2.1"⟩,
  ⟨.support, "NavierStokes/ActualParticularCycleData.lean", "(field_regular H T hN).2.2"⟩,
  ⟨.linear, "NavierStokes/ActualParticularCycleData.lean", "linear_bounds H hN"⟩
]

theorem cParticularFieldSources_cover_exactly :
    cParticularFieldSources.map CParticularFieldSource.field = cParticularFields := by
  decide

theorem cParticularFields_nodup : cParticularFields.Nodup := by
  decide

theorem cParticularField_count : cParticularFields.length = 12 := by
  decide

theorem cParticularFieldSources_have_locators :
    ∀ s ∈ cParticularFieldSources,
      s.sourceFile ≠ "" ∧ s.constructor ≠ "" := by
  decide

/-- The cycle-step constructor obtains its particular data from the analytic
and periodic run invariants; it does not accept the twelve fields separately. -/
def cParticularDataDependencies : List String := [
  "Invariant analytic input",
  "ActualCyclePeriodicity.Periodic input",
  "geometric threshold hN",
  "amplitude_bounds",
  "pressure_bounds",
  "coefficients_smooth",
  "pressure_coefficients_smooth",
  "gaussian_coefficients_smooth",
  "solenoidal",
  "gaussian_bounds",
  "field_regular",
  "pressure_field_smooth",
  "linear_bounds"
]

theorem cParticularDataDependencies_count :
    cParticularDataDependencies.length = 13 := by
  decide



/-! ## Particular amplitude/pressure bound dependency subgraph -/

inductive CParticularBoundNode where
  | amplitudeBounds
  | pressureBounds
  | assembledBounds
  | preservesCarriers
  | nativeInputSupport
  | nativeResidual
  | residualBand
  | geometricThreshold
  | analyticInvariantCarrier
  | analyticInvariantInputSupport
  | analyticInvariantResidual
  | nativeModulatedBound
  | nativeSourceBounds
  | weightedPhasePositiveJets
  | zeroGermSplit
  | localProductJetEstimate
  | modeMajorantFactorization
  deriving DecidableEq, Repr, Inhabited

structure CParticularBoundEdge where
  dependent : CParticularBoundNode
  prerequisite : CParticularBoundNode
  sourceFile : String
  application : String
  deriving DecidableEq, Repr

def cParticularBoundEdges : List CParticularBoundEdge := [
  ⟨.amplitudeBounds, .assembledBounds, "NavierStokes/ActualParticularCycleData.lean",
    "assembled_bounds projection .1, reindexed to the cycle label type"⟩,
  ⟨.pressureBounds, .assembledBounds, "NavierStokes/ActualParticularCycleData.lean",
    "assembled_bounds projection .2.1, reindexed to the cycle label type"⟩,
  ⟨.assembledBounds, .preservesCarriers, "NavierStokes/ActualParticularCycleData.lean",
    "preservesCarriers H"⟩,
  ⟨.assembledBounds, .nativeInputSupport, "NavierStokes/ActualParticularCycleData.lean",
    "native_inputSupport H"⟩,
  ⟨.assembledBounds, .nativeResidual, "NavierStokes/ActualParticularCycleData.lean",
    "native_residual H"⟩,
  ⟨.assembledBounds, .residualBand, "NavierStokes/ActualParticularCycleData.lean",
    "x.coefficients.residualBand"⟩,
  ⟨.assembledBounds, .geometricThreshold, "NavierStokes/ActualParticularCycleData.lean",
    "hN"⟩,
  ⟨.preservesCarriers, .analyticInvariantCarrier, "NavierStokes/ActualCyclePreservation.lean",
    "carrier field of incoming Invariant"⟩,
  ⟨.nativeInputSupport, .analyticInvariantInputSupport, "NavierStokes/ActualCyclePreservation.lean",
    "inputSupport field of incoming Invariant"⟩,
  ⟨.nativeResidual, .analyticInvariantResidual, "NavierStokes/ActualCyclePreservation.lean",
    "residual field of incoming Invariant, reindexed by native_residual"⟩,
  ⟨.nativeModulatedBound, .nativeSourceBounds, "NavierStokes/ActualCurrentParticularBounds.lean",
    "native_source_bounds hf"⟩,
  ⟨.nativeModulatedBound, .weightedPhasePositiveJets, "NavierStokes/ActualCurrentParticularBounds.lean",
    "weightedPhase_positive_jets_controlPatch m"⟩,
  ⟨.nativeModulatedBound, .zeroGermSplit, "NavierStokes/ActualCurrentParticularBounds.lean",
    "hzero: controlPatch membership or eventual zero germ"⟩,
  ⟨.nativeModulatedBound, .localProductJetEstimate, "NavierStokes/ActualCurrentParticularBounds.lean",
    "smul_mode_jet_bound_local"⟩,
  ⟨.nativeModulatedBound, .modeMajorantFactorization, "NavierStokes/ActualCurrentParticularBounds.lean",
    "mode_majorant_factorization"⟩
]

def cParticularBoundRank : CParticularBoundNode → Nat
  | .amplitudeBounds => 8
  | .pressureBounds => 8
  | .assembledBounds => 7
  | .preservesCarriers => 6
  | .nativeInputSupport => 6
  | .nativeResidual => 6
  | .residualBand => 6
  | .geometricThreshold => 6
  | .analyticInvariantCarrier => 5
  | .analyticInvariantInputSupport => 5
  | .analyticInvariantResidual => 5
  | .nativeModulatedBound => 8
  | .nativeSourceBounds => 7
  | .weightedPhasePositiveJets => 7
  | .zeroGermSplit => 7
  | .localProductJetEstimate => 7
  | .modeMajorantFactorization => 7

theorem cParticularBoundEdges_rank_decrease :
    ∀ e ∈ cParticularBoundEdges,
      cParticularBoundRank e.prerequisite < cParticularBoundRank e.dependent := by
  decide

theorem cParticularBoundEdges_have_locators :
    ∀ e ∈ cParticularBoundEdges,
      e.sourceFile ≠ "" ∧ e.application ≠ "" := by
  decide


end GATTS.CMI
