import Mathlib

/-!
GATTS-CMI identity-safe reuse kernel.

This file is a focused companion specification. It does not replace the
existing CMI claim semantics or establish cryptographic authenticity.
The concrete reuse identity must be constructed by the implementation from
the complete canonical dependency/evidence envelope and authenticated by
the external verifier.
-/

namespace GATTS.CMI.IdentitySafeReuse

/-- Epistemic verdicts. -/
inductive Verdict where
  | fail
  | abstain
  | pass
  deriving DecidableEq, Repr

/-- Fail dominates; abstention prevents an overall pass. -/
def combine : Verdict → Verdict → Verdict
  | .fail, _ => .fail
  | _, .fail => .fail
  | .abstain, _ => .abstain
  | _, .abstain => .abstain
  | .pass, .pass => .pass

infixl:70 " ⊗ " => combine

@[simp] theorem fail_absorbs_left (v : Verdict) :
    Verdict.fail ⊗ v = Verdict.fail := by
  cases v <;> rfl

@[simp] theorem fail_absorbs_right (v : Verdict) :
    v ⊗ Verdict.fail = Verdict.fail := by
  cases v <;> rfl

@[simp] theorem abstain_blocks_pass :
    Verdict.abstain ⊗ Verdict.pass = Verdict.abstain := rfl

@[simp] theorem pass_identity_left (v : Verdict) :
    Verdict.pass ⊗ v = v := by
  cases v <;> rfl

/--
Coverage is three-valued:
* some true  = measured and established;
* some false = measured and refuted;
* none       = missing/unknown evidence.
-/
def coverageVerdict : Option Bool → Verdict
  | some true => .pass
  | some false => .fail
  | none => .abstain

@[simp] theorem coverage_refuted_is_fail :
    coverageVerdict (some false) = .fail := rfl

@[simp] theorem coverage_missing_is_abstain :
    coverageVerdict none = .abstain := rfl

@[simp] theorem coverage_established_is_pass :
    coverageVerdict (some true) = .pass := rfl

/--
The identity compared by CRT. The commitment is an opaque digest in this
logical model; its production construction must bind all required inputs.
-/
structure ReuseIdentity where
  componentId : String
  commitment : String
  deriving DecidableEq, Repr

/--
Returns the first zero-based index where complete identities differ.
A length mismatch is a change at the first index beyond the common prefix.
-/
def firstChanged :
    List ReuseIdentity → List ReuseIdentity → Option Nat
  | [], [] => none
  | _ :: _, [] => some 0
  | [], _ :: _ => some 0
  | x :: xs, y :: ys =>
      if x = y then
        (firstChanged xs ys).map Nat.succ
      else
        some 0

/-- No stale index exists exactly when the complete ordered identities agree. -/
theorem firstChanged_eq_none_iff
    (recorded current : List ReuseIdentity) :
    firstChanged recorded current = none ↔ recorded = current := by
  induction recorded generalizing current with
  | nil =>
      cases current <;> simp [firstChanged]
  | cons x xs ih =>
      cases current with
      | nil => simp [firstChanged]
      | cons y ys =>
          simp only [firstChanged]
          by_cases h : x = y
          · simp [h, ih]
          · simp [h]

/-- CRT releases only when the complete ordered identity lists match. -/
def crtMayRelease
    (recorded current : List ReuseIdentity) : Bool :=
  decide (recorded = current)

theorem crt_release_iff_identity_equal
    (recorded current : List ReuseIdentity) :
    crtMayRelease recorded current = true ↔ recorded = current := by
  simp [crtMayRelease]

/-- CRT's diagnostic index agrees with its release decision. -/
theorem no_stale_index_iff_release
    (recorded current : List ReuseIdentity) :
    firstChanged recorded current = none ↔
      crtMayRelease recorded current = true := by
  rw [firstChanged_eq_none_iff, crt_release_iff_identity_equal]

/--
A changed identity at position i invalidates that position and the suffix.
This predicate is the obligation consumed by the execution/reverification
layer; it is not itself proof that re-execution has occurred.
-/
def indexRequiresReverification
    (firstChangedIndex index : Nat) : Prop :=
  firstChangedIndex ≤ index

theorem changed_position_requires_reverification
    (i : Nat) :
    indexRequiresReverification i i := by
  exact Nat.le_refl i

theorem suffix_requires_reverification
    {firstChangedIndex index : Nat}
    (h : firstChangedIndex ≤ index) :
    indexRequiresReverification firstChangedIndex index := h

end GATTS.CMI.IdentitySafeReuse
