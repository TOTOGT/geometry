-- PHAT v0.1 demo prelude: core Lean 4 only (no Mathlib).
-- NOTE: piApprox is an integer stand-in used to demonstrate a context-dependent symbol; it is NOT the real number pi.
namespace PhatDemo
def piApprox : Nat := 3
def dbl (n : Nat) : Nat := n + n
def sq (n : Nat) : Nat := n * n
def cube (n : Nat) : Nat := n * n * n
def isPrime (n : Nat) : Bool := decide (n ≥ 2) && (List.range n).all (fun d => decide (d < 2) || n % d != 0)
def primeCount (n : Nat) : Nat := ((List.range (n + 1)).filter isPrime).length
end PhatDemo
