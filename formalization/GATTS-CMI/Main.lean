import GATTS.Obligations

open GATTS.CMI

def main : IO Unit := do
  IO.println "GATTS-CMI foundation loaded."
  IO.println s!"m+5 mismatch disposition: {decideDisposition false false false}"
  IO.println s!"verified replacement disposition: {decideDisposition false true true}"
