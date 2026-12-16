import Std

namespace GATTS.Certification

/-- Operational decision; ABSTAIN is epistemic, not a truth value. -/
inductive Decision where
  | pass
  | fail
  | abstain
  | outOfEnvelope
  deriving DecidableEq, Repr

/-- The evidence-compatible states for a particular claim. -/
def Compatible (State : Type) (E : State → Prop) := E

/-- A claim interpreted as a predicate on states. -/
def StateClaim (State : Type) := State → Prop

/-- All evidence-compatible states satisfy the state claim. -/
def PassStateClaim {State : Type}
    (A : State → Prop) (P : StateClaim State) : Prop :=
  ∀ s, A s → P s

/-- All evidence-compatible states refute the state claim. -/
def FailStateClaim {State : Type}
    (A : State → Prop) (P : StateClaim State) : Prop :=
  ∀ s, A s → ¬ P s

/-- Evidence straddles both sides of a state claim. -/
def AbstainStateClaim {State : Type}
    (A : State → Prop) (P : StateClaim State) : Prop :=
  (∃ s, A s ∧ P s) ∧ (∃ s, A s ∧ ¬ P s)

/-- A nonempty compatible set is required for a meaningful decision. -/
def EvidenceConsistent {State : Type} (A : State → Prop) : Prop :=
  ∃ s, A s

/--
For state claims, PASS means universal containment; FAIL means all compatible
states refute the claim; mixed evidence yields ABSTAIN.
-/
theorem state_claim_trichotomy
    {State : Type} (A : State → Prop) (P : StateClaim State)
    (hne : EvidenceConsistent A) :
    PassStateClaim A P ∨ FailStateClaim A P ∨ AbstainStateClaim A P := by
  classical
  by_cases hp : PassStateClaim A P
  · exact Or.inl hp
  · by_cases hf : FailStateClaim A P
    · exact Or.inr (Or.inl hf)
    · right
      right
      have hnotPass : ∃ s, A s ∧ ¬ P s := by
        by_contra h
        push_neg at h
        exact hp h
      have hnotFail : ∃ s, A s ∧ P s := by
        rcases hne with ⟨s, hs⟩
        by_contra h
        push_neg at h
        exact hf (by
          intro t ht
          exact h t ht)
      exact ⟨hnotFail, hnotPass⟩

/-- An envelope is the explicitly declared domain of a guarantee. -/
def Envelope (State : Type) := State → Prop

/-- A universal guarantee is a claim about every state in its envelope. -/
def EnvelopeGuarantee {State : Type} :=
  Envelope State → StateClaim State

/-- PASS for a guarantee: every state in the envelope satisfies it. -/
def PassEnvelope {State : Type}
    (Ω : Envelope State) (P : StateClaim State) : Prop :=
  ∀ s, Ω s → P s

/-- FAIL for a universal guarantee: one verified in-envelope counterexample. -/
def FailEnvelope {State : Type}
    (Ω : Envelope State) (P : StateClaim State) : Prop :=
  ∃ s, Ω s ∧ ¬ P s

/--
ABSTAIN for a guarantee when available evidence neither proves the guarantee
nor supplies a verified counterexample. This is represented explicitly as
failure to establish either proof obligation, not as a truth value.
-/
def AbstainEnvelope {State : Type}
    (ProofAvailable CounterexampleAvailable : Prop) : Prop :=
  ¬ ProofAvailable ∧ ¬ CounterexampleAvailable

/-- The guarantee-level FAIL rule is witness-based, unlike state-claim FAIL. -/
theorem envelope_fail_refutes_pass
    {State : Type} (Ω : Envelope State) (P : StateClaim State)
    (hfail : FailEnvelope Ω P) :
    ¬ PassEnvelope Ω P := by
  intro hpass
  rcases hfail with ⟨s, hsΩ, hsNotP⟩
  exact hsNotP (hpass s hsΩ)

/-- An out-of-envelope state cannot receive an in-envelope prediction. -/
def InEnvelope {State : Type} (Ω : Envelope State) (s : State) : Prop :=
  Ω s

/-- Statistical prediction keeps its calibration semantics explicit. -/
structure StatisticalPrediction where
  value : String
  calibrationLevel : Nat
  calibrationDescription : String
  calibrationEvidenceId : String
  deriving Repr

/-- A deterministic proof certificate is not a statistical prediction. -/
structure DeterministicCertificate (Claim : Prop) where
  proof : Claim
  evidenceId : String
  envelopeDescription : String
  deriving Repr

/-- Statistical coverage and deterministic validity are different contracts. -/
def IsStatisticalLevel (p : StatisticalPrediction) (level : Nat) : Prop :=
  p.calibrationLevel = level

/--
A certificate is admissible only when the claim's envelope and evidence
version are explicitly bound. These strings are identifiers; their cryptographic
integrity must be supplied by the implementation layer.
-/
structure ClaimContract where
  claimId : String
  claimVersion : String
  envelopeId : String
  evidenceVersion : String
  owner : String
  deriving Repr

/-- Boundary guard: prediction may be issued only for in-envelope inputs. -/
def predictionPermitted {State : Type}
    (Ω : Envelope State) (s : State) : Prop :=
  Ω s

theorem outside_envelope_blocks_prediction
    {State : Type} (Ω : Envelope State) (s : State)
    (h : ¬ Ω s) : ¬ predictionPermitted Ω s := by
  exact h

/-- Prediction expiry, distribution shift and definition changes invalidate
the contract and require recalibration or re-certification. -/
inductive InvalidationTrigger where
  | distributionShift
  | definitionChanged
  | expired
  | boundVersionChanged
  | provenanceCorrupted
  deriving DecidableEq, Repr

end GATTS.Certification
