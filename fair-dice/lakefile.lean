import Lake
open Lake DSL

package «fair-dice»

@[default_target]
lean_lib FairDice

lean_exe «fair-dice» where
  root := `Main

require mathlib from git
  "https://github.com/leanprover-community/mathlib4"
