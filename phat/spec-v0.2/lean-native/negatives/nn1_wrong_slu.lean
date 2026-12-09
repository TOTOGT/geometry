import PhatCore
namespace PhatDemo
def dbl (n : Nat) : Nat := n + n
def piApprox : Nat := 3
def primeCountStub (n : Nat) : Nat := n
end PhatDemo
namespace arith
abbrev double := PhatDemo.dbl
end arith
namespace geometry
abbrev π : Nat := PhatDemo.piApprox
end geometry
namespace counting
abbrev π := PhatDemo.primeCountStub
end counting
open arith

phat_object bad_slu {
  slu: for every natural number n, the double of n is equal to the product of n and n ;
  math: ∀ n : ℕ, double(n) = n + n ;
  proof: (fun n => rfl) ;
}
