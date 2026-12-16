import GATTS.ProofCarrying

namespace GATTS.CMI

/--
A rank is a well-founded proof order when every prerequisite has strictly
smaller rank than the obligation that uses it. This rules out circular
justification in the accepted proof graph.
-/
def RankedDependencyOrder (G : DependencyGraph) (rank : Obligation → Nat) : Prop :=
  ∀ dependent prerequisite,
    dependsOn G dependent prerequisite →
    rank prerequisite < rank dependent

/--
Global soundness by induction on the dependency rank.

For every accepted obligation, its proof-carrying witness derives the formal
statement from all prerequisites. Dependency closure ensures those
prerequisites are also accepted. Strict rank decrease makes their targets
available by strong induction. The correspondence equivalence then yields
the intended target claim.
-/
theorem well_founded_selective_recovery_sound
    (G : DependencyGraph)
    (rank : Obligation → Nat)
    (hRank : RankedDependencyOrder G rank)
    (accepted : List Obligation)
    (hClosed : DependencyClosed G accepted)
    (Target : Obligation → Prop)
    (certificate :
      ∀ o, o ∈ accepted → ProofCarryingObligation Target G o) :
    ∀ o, o ∈ accepted → Target o := by
  have proveAtRank :
      ∀ n o, rank o = n → o ∈ accepted → Target o := by
    intro n
    induction n using Nat.strong_induction_on with
    | h n ih =>
        intro o hRankO hAccepted
        let c := certificate o hAccepted
        apply proof_carrying_obligation_sound c
        intro prerequisite hPrerequisite
        have hEdge : dependsOn G o prerequisite :=
          c.edge_of_prerequisite prerequisite hPrerequisite
        have hPrerequisiteAccepted : prerequisite ∈ accepted :=
          hClosed o prerequisite hAccepted hEdge
        have hSmaller : rank prerequisite < n := by
          rw [← hRankO]
          exact hRank o prerequisite hEdge
        exact ih (rank prerequisite) hSmaller prerequisite rfl
          hPrerequisiteAccepted
  intro o hAccepted
  exact proveAtRank (rank o) o rfl hAccepted

/--
The accepted graph must be dependency-closed. Otherwise a node could be
accepted while omitting a premise needed by its proof witness.
-/
theorem accepted_graph_cannot_omit_prerequisite
    (G : DependencyGraph) (accepted : List Obligation)
    (hClosed : DependencyClosed G accepted)
    {dependent prerequisite : Obligation}
    (hDependent : dependent ∈ accepted)
    (hEdge : dependsOn G dependent prerequisite) :
    prerequisite ∈ accepted :=
  hClosed dependent prerequisite hDependent hEdge


end GATTS.CMI
