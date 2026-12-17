import Std
namespace Grodzins
-- Five annual counts, earliest first. The type enforces the bound 0..4.
structure Plan where
  a : Fin 5
  b : Fin 5
  c : Fin 5
  d : Fin 5
  e : Fin 5

def young (s : Plan) := s.a.val + s.b.val + s.c.val + s.d.val + s.e.val
def cohort (age : Nat) (k : Fin 5) := age*k.val + (age+20)*(4-k.val)
def total (s : Plan) :=
  800 + cohort 34 s.a + cohort 33 s.b + cohort 32 s.c +
    cohort 31 s.d + cohort 30 s.e
def under32 (s : Plan) := s.d.val + s.e.val

theorem balance (s : Plan) : total s + 20 * young s = 1840 := by
  unfold total cohort young
  omega

def early : Plan := ⟨4,0,0,0,0⟩
def late : Plan := ⟨0,0,0,0,4⟩
theorem collision : total early = total late ∧ under32 early ≠ under32 late := by
  decide

-- At fixed population, retaining total age is equivalent to retaining the exact mean.
theorem noDecoder : ¬ ∃ f : Nat → Nat, ∀ s : Plan, f (total s) = under32 s := by
  rintro ⟨f,h⟩
  exact collision.2 ((h early).symm.trans ((congrArg f collision.1).trans (h late)))

#print axioms balance
#print axioms collision
#print axioms noDecoder
end Grodzins
