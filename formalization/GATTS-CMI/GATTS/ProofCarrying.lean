import GATTS.Obligations

namespace GATTS.CMI

/--
Stable source coordinates attached to a proof or derivation.
These strings are identifiers only: this Lean structure does not itself
authenticate a digest or prove that a remote source is immutable.
-/
structure SourceBinding where
  sourceId : String
  revision : String
  contentDigest : String
  locator : String
  deriving Repr, DecidableEq

/--
A proof-to-claim correspondence witness.  The equivalence is the mathematical
obligation; SourceBinding records where the two statements were audited.
-/
structure CorrespondenceWitness
    (Target : Obligation → Prop) (o : Obligation) where
  FormalStatement : Prop
  formalProof : FormalStatement
  correspondence : FormalStatement ↔ Target o
  source : SourceBinding

theorem correspondence_witness_proves_target
    {Target : Obligation → Prop} {o : Obligation}
    (w : CorrespondenceWitness Target o) : Target o :=
  w.correspondence.mp w.formalProof

/--
A dependency witness binds the exact prerequisite list to the graph and gives
a derivation of the dependent target from proofs of those prerequisites.
The two membership implications make the recorded neighborhood exact:
there are no silently omitted or invented edges for this node.
-/
structure DependencyDerivation
    (Target : Obligation → Prop)
    (G : DependencyGraph) (dependent : Obligation) where
  prerequisites : List Obligation
  edge_of_prerequisite :
    ∀ prerequisite, prerequisite ∈ prerequisites →
      dependsOn G dependent prerequisite
  prerequisite_of_edge :
    ∀ prerequisite, dependsOn G dependent prerequisite →
      prerequisite ∈ prerequisites
  derive :
    (∀ prerequisite, prerequisite ∈ prerequisites →
      Target prerequisite) → Target dependent
  source : SourceBinding

/-- A dependency derivation is sound when all its listed prerequisites hold. -/
theorem dependency_derivation_sound
    {Target : Obligation → Prop} {G : DependencyGraph}
    {dependent : Obligation}
    (d : DependencyDerivation Target G dependent)
    (hPrerequisites :
      ∀ prerequisite, prerequisite ∈ d.prerequisites →
        Target prerequisite) :
    Target dependent :=
  d.derive hPrerequisites

/--
A proof-carrying obligation combines a formal theorem, its semantic
correspondence, and a derivation whose graph neighborhood is exact.
-/
structure ProofCarryingObligation
    (Target : Obligation → Prop)
    (G : DependencyGraph) (o : Obligation) where
  correspondence : CorrespondenceWitness Target o
  dependencies : DependencyDerivation Target G o

/--
Local proof-carrying soundness.  The result is conditional on supplying
certified targets for every declared prerequisite.  Global soundness still
requires a well-founded dependency order or another independently justified
method for establishing those prerequisite targets.
-/
theorem proof_carrying_obligation_sound
    {Target : Obligation → Prop} {G : DependencyGraph}
    {o : Obligation}
    (c : ProofCarryingObligation Target G o)
    (hPrerequisites :
      ∀ prerequisite,
        prerequisite ∈ c.dependencies.prerequisites →
        Target prerequisite) :
    Target o :=
  c.dependencies.derive hPrerequisites

/-- Every declared prerequisite is an actual graph edge. -/
theorem proof_carrying_edges_are_recorded
    {Target : Obligation → Prop} {G : DependencyGraph}
    {o prerequisite : Obligation}
    (c : ProofCarryingObligation Target G o)
    (h : prerequisite ∈ c.dependencies.prerequisites) :
    dependsOn G o prerequisite :=
  c.dependencies.edge_of_prerequisite prerequisite h

/-- Every graph edge into a proof-carrying node is declared by its witness. -/
theorem graph_edges_are_not_omitted
    {Target : Obligation → Prop} {G : DependencyGraph}
    {o prerequisite : Obligation}
    (c : ProofCarryingObligation Target G o)
    (h : dependsOn G o prerequisite) :
    prerequisite ∈ c.dependencies.prerequisites :=
  c.dependencies.prerequisite_of_edge prerequisite h

end GATTS.CMI
