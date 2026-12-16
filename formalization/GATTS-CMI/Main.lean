import GATTS.Obligations
import GATTS.Benchmark
import GATTS.Recovery
import GATTS.ClaimSemantics

open GATTS.CMI

def main : IO Unit := do
  IO.println "GATTS-CMI foundation loaded."
  IO.println s!"m+5 mismatch with no replacement: {decideDisposition false none}"
  IO.println s!"verified replacement: {decideDisposition false (some (true, true))}"
  IO.println s!"pressure-flux replacement pending audit: {decideDisposition false none}"
