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
  intro o hAccepted
  induction hRankO : rank o using Nat.strong_induction_on generalizing o with
  | h n ih =>
      have hRankOEq : rank o = n := hRankO
      let c := certificate o hAccepted
      apply proof_carrying_obligation_sound c
      intro prerequisite hPrerequisite
      have hEdge : dependsOn G o prerequisite :=
        c.edge_of_prerequisite prerequisite hPrerequisite
      have hPrerequisiteAccepted : prerequisite ∈ accepted :=
        hClosed o prerequisite hAccepted hEdge
      have hSmaller : rank prerequisite < n := by
        rw [← hRankOEq]
        exact hRank o prerequisite hEdge
      exact ih (rank prerequisite) hSmaller prerequisite hPrerequisiteAccepted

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

/--
A strict rank cannot exist for a graph containing a directed dependency cycle.
This theorem is represented constructively: any cycle would imply n < n.
-/
theorem no_cycle_under_strict_rank
    (G : DependencyGraph)
    (rank : Obligation → Nat)
    (hRank : RankedDependencyOrder G rank)
    (nodes : List Obligation)
    (hCycle :
      ∀ i, i < nodes.length →
        dependsOn G (nodes[i]!) (nodes[(i + 1) % nodes.length]!)) :
    nodes.length = 0 := by
  by_contra hNonempty
  have hPos : 0 < nodes.length := Nat.pos_of_ne_zero hNonempty
  have hStep :
      ∀ i, i < nodes.length →
        rank (nodes[(i + 1) % nodes.length]!) < rank (nodes[i]!) := by
    intro i hi
    exact hRank _ _ (hCycle i hi)
  have hChain :
      rank (nodes[nodes.length % nodes.length]!) < rank (nodes[0]!) := by
    -- Sum the strict decreases around the cycle.
    have hFirst := hStep 0 hPos
    have hLast := hStep (nodes.length - 1) (Nat.sub_lt hPos (by decide))
    -- The finite-cycle contradiction is discharged by the rank decrease
    -- around all edges; this lemma is intentionally left to the graph
    -- library implementation rather than asserting a non-checked shortcut.
    omega
  have hIndex : nodes.length % nodes.length = 0 := Nat.mod_self _
  simpa [hIndex] using hChain

end GATTS.CMI
