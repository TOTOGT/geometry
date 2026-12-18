import Lean
open Lean
set_option maxHeartbeats 0
namespace ProofTrace
def traceRoots (roots : Array Name) (file : String) : CoreM Unit := do
  let env := (← getEnv).setExporting false
  let kernel := env.checked.get
  let out ← IO.FS.Handle.mk file .write
  let mut seen : NameSet := {}
  let mut todo := roots
  for n in roots do
    let axs ← collectAxioms n
    out.putStrLn (toJson ("root", n.toString, axs.map Name.toString)).compress
  while !todo.isEmpty do
    let n := todo.back!
    todo := todo.pop
    if seen.contains n then continue
    seen := seen.insert n
    let some c := kernel.find? n | throwError "missing dependency {n}"
    let ty := c.type.getUsedConstants
    let body := match c with
      | .defnInfo v => v.value.getUsedConstants
      | .thmInfo v => v.value.getUsedConstants
      | .opaqueInfo v => v.value.getUsedConstants
      | .inductInfo v => v.ctors.toArray
      | _ => #[]
    let kind := match c with
      | .axiomInfo _ => "axiom"
      | .thmInfo _ => "theorem"
      | .inductInfo _ => "inductive"
      | .opaqueInfo _ => "opaque"
      | .defnInfo _ => "definition"
      | _ => "primitive"
    out.putStrLn (toJson (kind,n.toString,ty.map Name.toString,body.map Name.toString)).compress
    todo := todo ++ ty ++ body
  out.flush
end ProofTrace
