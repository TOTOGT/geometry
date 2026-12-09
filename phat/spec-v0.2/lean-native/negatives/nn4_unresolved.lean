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

phat_object u { math: triple(2) = 6 ; proof: (by decide) ; }
