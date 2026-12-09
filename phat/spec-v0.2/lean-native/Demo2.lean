import PhatCoreScoped
open Lean
open scoped PhatNative

namespace PhatDemo
def piApprox : Nat := 3
def dbl (n : Nat) : Nat := n + n
def sq (n : Nat) : Nat := n * n
def primeCountStub (n : Nat) : Nat := n
end PhatDemo

-- contexts are namespaces; the SLU word for a symbol is the constant name inside the context
namespace arith
abbrev double := PhatDemo.dbl
abbrev square := PhatDemo.sq
end arith
namespace geometry
abbrev π : Nat := PhatDemo.piApprox
end geometry
namespace counting
abbrev π := PhatDemo.primeCountStub
end counting

open arith

phat_object dbl_def {
  slu:  for every natural number n, the double of n is equal to the sum of n and n ;
  math: ∀ n : ℕ, double(n) = n + n ;
  lean: ∀ n : Nat, PhatDemo.dbl n = n + n ;
  proof: fun n => rfl ;
}
phat_object sq_def {
  slu:  for every natural number n, the square of n is equal to the product of n and n ;
  math: ∀ n : ℕ, square(n) = n · n ;
  proof: fun n => rfl ;
}
phat_object dbl_two { math: double(2) = 4 ; proof: (by decide) ; }

section geo
open geometry
phat_object pi_ge_three { slu: π is at least 3 ; math: π ≥ 3 ; lean: PhatDemo.piApprox ≥ 3 ; proof: (by decide) ; }
end geo
