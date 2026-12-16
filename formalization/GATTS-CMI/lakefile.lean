import Lake
open Lake DSL

package «gatts-cmi» where
  version := v!"0.1.0"

lean_lib GATTS

lean_exe gatts_cmi where
  root := `Main
