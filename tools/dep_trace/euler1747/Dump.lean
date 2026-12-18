import Trace
import FullLevelEuler
run_cmd do
  let roots ← IO.FS.lines "roots.txt"
  Lean.Elab.Command.liftCoreM <| ProofTrace.traceRoots (roots.map String.toName) "graph.jsonl"
