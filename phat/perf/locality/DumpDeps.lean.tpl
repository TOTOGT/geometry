import @IMPORT@
open Lean Elab Command

/-- Dump the declaration dependency graph of every module whose root is `pre`: index in environment order, kind, module index, and used constants (type = 1, value only = 2). -/
elab "#dumpdeps " pre:str out:str : command => do
  let env ← getEnv
  let h ← IO.FS.Handle.mk out.getString .write
  let mut idx : Std.HashMap Name Nat := {}
  let mut order : Array (Name × Nat) := #[]
  let mut i := 0
  for hi : mi in [0:env.header.moduleNames.size] do
    let mn := env.header.moduleNames[mi]!
    if (mn.toString.startsWith pre.getString) then
      for c in env.header.moduleData[mi]!.constNames do
        if true then
          idx := idx.insert c i; order := order.push (c, mi); i := i + 1
  h.putStrLn s!"#N\t{i}"
  let mut j := 0
  for (c, mi) in order do
    match env.find? c with
    | none => pure ()
    | some ci =>
      let kind := match ci with
        | .axiomInfo _ => 0 | .defnInfo _ => 1 | .thmInfo _ => 2 | .opaqueInfo _ => 3 | .quotInfo _ => 4 | .inductInfo _ => 5 | .ctorInfo _ => 6 | .recInfo _ => 7
      let ty := ci.type.getUsedConstants
      let va := match ci.value? with | some v => v.getUsedConstants | none => #[]
      let mut ds : Array String := #[]
      let mut seen : Std.HashSet Nat := {}
      for d in ty do
        if let some k := idx.get? d then
          if k != j && !seen.contains k then seen := seen.insert k; ds := ds.push s!"{k}:1"
      for d in va do
        if let some k := idx.get? d then
          if k != j && !seen.contains k then seen := seen.insert k; ds := ds.push s!"{k}:2"
      h.putStrLn s!"{j}\t{kind}\t{mi}\t{String.intercalate "," ds.toList}"
    j := j + 1
  h.flush
