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

end GATTS.CMI
