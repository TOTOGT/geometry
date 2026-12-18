import Trace
axiom bad : True
theorem clean : True := True.intro
theorem dirty : True := bad
theorem indirect : True := dirty
run_cmd Lean.Elab.Command.liftCoreM <| ProofTrace.traceRoots #[`clean] "clean.jsonl"
run_cmd Lean.Elab.Command.liftCoreM <| ProofTrace.traceRoots #[`indirect] "dirty.jsonl"
