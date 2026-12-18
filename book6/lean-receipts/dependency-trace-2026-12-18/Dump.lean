import Trace
import Grodzins
import HeatLimit
import Profile
run_cmd do
  let roots ← IO.FS.lines "roots.txt"
  Lean.Elab.Command.liftCoreM <| ProofTrace.traceRoots (roots.map String.toName) "graph.jsonl"
