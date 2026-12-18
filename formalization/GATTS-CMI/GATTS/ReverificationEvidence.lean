import Init
import GATTS.IdentitySafeReuse

/-!
GATTS-CMI re-verification evidence contract.

A record is admissible only when it is bound to the exact current component
identity, has non-empty execution/verifier/policy/evidence identifiers, and
carries PASS. A suffix is covered only when the ordered record identities
exactly equal the current chain suffix, execution IDs are unique, and
sequence numbers strictly increase.

This is a logical shape/consistency contract, not proof that an external
execution occurred or that a digest/signature is authentic. Those claims
must be checked by the trusted verifier and anchored outside this module.
-/

namespace GATTS.CMI.ReverificationEvidence

open GATTS.CMI.IdentitySafeReuse

/-- Minimal provenance carried by one re-verification event. -/
structure ReverificationRecord where
  identity : ReuseIdentity
  executionId : String
  verifierVersion : String
  policyVersion : String
  evidenceDigest : String
  sequence : Nat
  verdict : Verdict
  deriving DecidableEq, Repr

/-- A record must identify its execution, verifier, policy, and evidence. -/
def RecordWellFormed (r : ReverificationRecord) : Prop :=
  r.executionId ≠ "" ∧
  r.verifierVersion ≠ "" ∧
  r.policyVersion ≠ "" ∧
  r.evidenceDigest ≠ "" ∧
  r.verdict = .pass

/-- Sequence numbers are strictly increasing in record order. -/
def StrictlyIncreasing : List Nat → Prop
  | [] => True
  | [_] => True
  | x :: y :: rest => x < y ∧ StrictlyIncreasing (y :: rest)

/--
Evidence covers the invalidated suffix iff:
1. record identities equal the exact current suffix in order;
2. every record is complete and PASS;
3. execution IDs are unique (no duplicate-record replay);
4. sequence numbers strictly increase.

The verifier must separately authenticate each execution and evidence digest.
-/
def suffixReverificationEvidenceValid
    (current : List ReuseIdentity)
    (firstChangedIndex : Nat)
    (records : List ReverificationRecord) : Prop :=
  records.map ReverificationRecord.identity = current.drop firstChangedIndex ∧
  (∀ r ∈ records, RecordWellFormed r) ∧
  (records.map ReverificationRecord.executionId).Nodup ∧
  StrictlyIncreasing (records.map ReverificationRecord.sequence)

theorem records_bind_to_exact_current_suffix
    {current : List ReuseIdentity}
    {firstChangedIndex : Nat}
    {records : List ReverificationRecord}
    (h : suffixReverificationEvidenceValid current firstChangedIndex records) :
    records.map ReverificationRecord.identity = current.drop firstChangedIndex :=
  h.1

theorem every_suffix_record_is_well_formed_and_passes
    {current : List ReuseIdentity}
    {firstChangedIndex : Nat}
    {records : List ReverificationRecord}
    (h : suffixReverificationEvidenceValid current firstChangedIndex records)
    (r : ReverificationRecord)
    (hr : r ∈ records) :
    RecordWellFormed r :=
  h.2.1 r hr

theorem suffix_execution_ids_are_unique
    {current : List ReuseIdentity}
    {firstChangedIndex : Nat}
    {records : List ReverificationRecord}
    (h : suffixReverificationEvidenceValid current firstChangedIndex records) :
    (records.map ReverificationRecord.executionId).Nodup :=
  h.2.2.1

theorem suffix_sequences_are_strictly_increasing
    {current : List ReuseIdentity}
    {firstChangedIndex : Nat}
    {records : List ReverificationRecord}
    (h : suffixReverificationEvidenceValid current firstChangedIndex records) :
    StrictlyIncreasing (records.map ReverificationRecord.sequence) :=
  h.2.2.2

end GATTS.CMI.ReverificationEvidence
