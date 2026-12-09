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

-- Lean cannot tell that this SLU sentence is misleading when it is consistent with the math: it is accepted
phat_object ok_misleading_note { slu: the double of 2 is equal to 4 ; math: double(2) = 4 ; proof: (by decide) ; }
