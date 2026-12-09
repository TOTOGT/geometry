/- PHAT native pilot (Lean 4 core, no Mathlib).
   Question: can the three-dimension object (SLU / math / Lean) be hosted inside Lean itself?
   Scope of this PILOT: numerals, variables, + and *, = and >=, forall over Nat, unary function symbols and
   constants.  Contexts are Lean namespaces; a symbol is an ordinary Lean constant, so its identity is its full
   name and ambiguity is Lean's own overload resolution.  The SLU word for a symbol is the (single-token)
   constant name; multi-word SLU phrases such as "prime count" are NOT supported here.
   Nothing in this file decides whether an SLU sentence means what a human reads into it. -/
import Lean
open Lean Elab Command Term Meta

namespace PhatNative
declare_syntax_cat phatm   -- math dimension
declare_syntax_cat phats   -- SLU dimension

scoped syntax:max num : phatm
scoped syntax:max ident : phatm
scoped syntax:max ident "(" phatm ")" : phatm
scoped syntax:65 phatm:65 " + " phatm:66 : phatm
scoped syntax:70 phatm:70 " * " phatm:71 : phatm
scoped syntax:70 phatm:70 " · " phatm:71 : phatm
scoped syntax:max "(" phatm ")" : phatm
scoped syntax:50 phatm:51 " = " phatm:51 : phatm
scoped syntax:50 phatm:51 " ≥ " phatm:51 : phatm
scoped syntax "∀ " ident " : " "ℕ" ", " phatm : phatm

scoped syntax "[phatm|" phatm "]" : term
scoped macro_rules
  | `([phatm| $n:num]) => `($n)
  | `([phatm| $x:ident]) => `($x)
  | `([phatm| $f:ident ( $a )]) => `($f [phatm| $a])
  | `([phatm| $a + $b]) => `([phatm| $a] + [phatm| $b])
  | `([phatm| $a * $b]) => `([phatm| $a] * [phatm| $b])
  | `([phatm| $a · $b]) => `([phatm| $a] * [phatm| $b])
  | `([phatm| ( $a )]) => `(([phatm| $a]))
  | `([phatm| $a = $b]) => `([phatm| $a] = [phatm| $b])
  | `([phatm| $a ≥ $b]) => `([phatm| $a] ≥ [phatm| $b])
  | `([phatm| ∀ $x : ℕ, $b]) => `(∀ $x:ident : Nat, [phatm| $b])

scoped syntax:max num : phats
scoped syntax:max ident : phats
scoped syntax:max "the " ident " of " phats:max : phats
scoped syntax:max "the " "sum " "of " phats:max " and " phats:max : phats
scoped syntax:max "the " "product " "of " phats:max " and " phats:max : phats
scoped syntax:50 phats:51 " is " "equal " "to " phats:51 : phats
scoped syntax:50 phats:51 " is " "at " "least " phats:51 : phats
scoped syntax "for " "every " "natural " "number " ident ", " phats : phats

scoped syntax "[phats|" phats "]" : term
scoped macro_rules
  | `([phats| $n:num]) => `($n)
  | `([phats| $x:ident]) => `($x)
  | `([phats| the $f:ident of $a]) => `($f [phats| $a])
  | `([phats| the sum of $a and $b]) => `([phats| $a] + [phats| $b])
  | `([phats| the product of $a and $b]) => `([phats| $a] * [phats| $b])
  | `([phats| $a is equal to $b]) => `([phats| $a] = [phats| $b])
  | `([phats| $a is at least $b]) => `([phats| $a] ≥ [phats| $b])
  | `([phats| for every natural number $x, $b]) => `(∀ $x:ident : Nat, [phats| $b])

/-- `phat_object NAME { slu: ... ; math: ... ; lean: ... ; proof: ... }` : elaborate every dimension present,
    require them to be definitionally the same statement, then declare `phat_NAME`. -/
syntax "phat_object " ident " {"
  (" slu: " phats " ; ")? (" math: " phatm " ; ")? (" lean: " term " ; ")? " proof: " term " ; " "}" : command

elab_rules : command
  | `(phat_object $n:ident { $[slu: $s? ;]? $[math: $m? ;]? $[lean: $l? ;]? proof: $p ; }) => do
    let mut dims : Array (String × Term) := #[]
    if let some s := s? then dims := dims.push ("slu",  ← `([phats| $s]))
    if let some m := m? then dims := dims.push ("math", ← `([phatm| $m]))
    if let some l := l? then dims := dims.push ("lean", l)
    if dims.isEmpty then throwError "[E_SYNTAX] object {n.getId} has no dimension"
    let canon := dims[dims.size - 1]!.2   -- the Lean-most dimension present
    liftTermElabM do
      let mut ref? : Option Expr := none
      for (lbl, t) in dims do
        let e ← instantiateMVars (← Term.elabType t)
        Term.synthesizeSyntheticMVarsNoPostponing
        let e ← instantiateMVars e
        match ref? with
        | none => ref? := some e
        | some r =>
          unless (← isDefEq r e) do
            throwError "[E_{lbl.toUpper}_MISMATCH] the {lbl} dimension of {n.getId} elaborates to a different statement:{indentExpr e}\nthan the first dimension:{indentExpr r}"
    let nm := mkIdent (Name.mkSimple s!"phat_{n.getId}")
    elabCommand (← `(theorem $nm : $canon := $p))
    elabCommand (← `(#print axioms $nm))
end PhatNative
